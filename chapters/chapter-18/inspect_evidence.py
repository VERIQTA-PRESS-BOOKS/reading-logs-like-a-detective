#!/usr/bin/env python3
"""Derive blocker from preserved simulated database sources, not a PID constant."""
import argparse, json
from collections import Counter
from datetime import datetime
from pathlib import Path
SCHEMA = {
 'app.jsonl': ('orders-api', {'pool_checkout','acquire_started','acquire_timeout'}),
 'pool.jsonl': ('orders-pool', {'pool_snapshot'}),
 'postgres-server.jsonl': ('postgres-server', {'lock_wait'}),
 'pg-activity.jsonl': ('pg_stat_activity', {'backend_state'}),
 'pg-blockers.jsonl': ('pg_blocking_pids', {'blocking_result'}),
 'context.jsonl': (None, {'select_one_ok','query_error'})
}
def fail(msg): raise ValueError(msg)
def load(root):
    rows=[]
    for file,(source,events) in SCHEMA.items():
        path=root/file
        for line,text in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            try:
                r=json.loads(text)
                if not isinstance(r,dict) or r.get('event') not in events or (source and r.get('source')!=source): fail('source/event mismatch')
                dt=datetime.fromisoformat(r['time'].replace('Z','+00:00'))
                if not dt.tzinfo or dt.utcoffset() is None: fail('timezone missing')
                r['_dt']=dt; r['_origin']=f'{file}:{line}'
                rows.append(r)
            except (KeyError,TypeError,ValueError) as exc: fail(f'{file}:{line}: {exc}')
    return rows
def only(rows,label):
    if len(rows)!=1: fail(f'{label}: expected one, found {len(rows)}')
    return rows[0]
def positive_int(x): return type(x) is int and x>0
def inspect(root):
    records=load(root)
    find=lambda kind:[r for r in records if r['event']==kind]
    starts=find('acquire_started'); ends=find('acquire_timeout'); snapshots=find('pool_snapshot')
    start=only(starts,'acquisition start'); end=only(ends,'acquisition timeout'); pool=only(snapshots,'pool snapshot')
    if any(r.get('pool')!='orders-primary' for r in starts+ends+snapshots+find('pool_checkout')): fail('pool scope changed')
    if not start.get('acquisition_id') or start.get('acquisition_id')!=end.get('acquisition_id') or start.get('request_id')!=end.get('request_id'): fail('acquisition identity mismatch')
    if not positive_int(end.get('wait_ms')) or int((end['_dt']-start['_dt']).total_seconds()*1000)!=end['wait_ms']: fail('acquisition duration mismatch')
    if not start['_dt']<pool['_dt']<end['_dt']: fail('pool observation outside acquisition')
    if not all(type(pool.get(k)) is int and pool[k]>=0 for k in ('max_size','in_use','idle','pending')): fail('bad pool counters')
    if pool['max_size']!=2 or pool['max_size']!=pool['in_use']+pool['idle'] or pool['in_use']!=2 or pool['pending']!=1 or pool.get('pending_ids')!=[start['acquisition_id']]: fail('pool inconsistent')
    checkouts=find('pool_checkout')
    if len(checkouts)!=pool['in_use'] or any(r['_dt']>pool['_dt'] for r in checkouts): fail('checkout count or time')
    handles=[r.get('handle') for r in checkouts]
    if len(set(handles))!=len(handles) or set(handles)!=set(pool.get('occupied_handles',[])): fail('handle conflict')
    joins={}
    for checkout in checkouts:
        key=(checkout.get('server_id'),checkout.get('backend_pid'),checkout.get('session_id'))
        if not key[0] or not positive_int(key[1]) or not key[2] or not checkout.get('backend_start') or key in joins: fail('invalid checkout session identity')
        joins[key]=checkout
    states=find('backend_state'); blockers=find('blocking_result'); waits=find('lock_wait')
    if len(blockers)!=len(checkouts) or len(waits)!=len(checkouts): fail('missing/extra blocking evidence')
    snapshot_ids={r.get('snapshot_id') for r in states+blockers}
    if len(snapshot_ids)!=1 or None in snapshot_ids or any(r['_dt']!=pool['_dt'] for r in states+blockers): fail('snapshots inconsistent')
    state_by_key={}; blocker_by_key={}; waiter_pids=[]; blocking_pids=[]
    for r in states:
        key=(r.get('server_id'),r.get('pid'),r.get('session_id'))
        if None in key or key in state_by_key: fail('duplicate or incomplete backend identity')
        state_by_key[key]=r
    for r in blockers:
        key=(r.get('server_id'),r.get('pid'),r.get('session_id'))
        if None in key or key in blocker_by_key: fail('duplicate blocker result')
        blocker_by_key[key]=r
    for key,checkout in joins.items():
        st=only([r for k,r in state_by_key.items() if k==key],'waiter state')
        br=only([r for k,r in blocker_by_key.items() if k==key],'blocker result')
        wl=only([r for r in waits if (r.get('server_id'),r.get('pid'),r.get('session_id'))==key],'wait log')
        if st.get('backend_start')!=checkout.get('backend_start') or br.get('backend_start')!=checkout.get('backend_start') or wl.get('backend_start')!=checkout.get('backend_start'): fail('backend session lifetime mismatch')
        if st.get('state')!='active' or st.get('wait_type')!='Lock' or st.get('wait_event')!='transactionid': fail('waiter state contradicted')
        if len(br.get('blocked_by',[]))!=1 or not positive_int(br['blocked_by'][0]): fail('ambiguous blocking relation')
        if not wl.get('lock_target') or not positive_int(wl.get('wait_ms')) or not wl['_dt']<=pool['_dt']: fail('invalid lock log')
        if str(br['blocked_by'][0]) not in wl.get('message',''): fail('lock message contradicts blocker')
        waiter_pids.append(key[1]);blocking_pids.append(br['blocked_by'][0])
    if len(set(blocking_pids))!=1: fail('multiple blockers; no unique cause')
    blocker_pid=blocking_pids[0]
    matches=[r for r in states if r.get('pid')==blocker_pid and r.get('server_id')==next(iter(joins))[0]]
    blocker=only(matches,'blocking backend')
    if blocker.get('state')!='idle in transaction' or blocker.get('wait_type')!='Client': fail('blocker state contradicted')
    print(f'raw_records={len(records)} source_files={len(SCHEMA)}')
    print(f'pool_capacity={pool["max_size"]} occupied={pool["in_use"]} pending={pool["pending"]}')
    print('waiting_backends='+','.join(map(str,sorted(waiter_pids))))
    print(f'blocking_backend={blocker_pid} state={blocker["state"]}')
    print(f'acquisition={start["acquisition_id"]} timeout_ms={end["wait_ms"]}')
    print('supported_chain=LOCK_WAITS_OCCUPY_POOL_SLOTS; ACQUISITION_TIMES_OUT')
    print('why_transaction_remained_open=UNDETERMINED')
    return blocker_pid
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence_dir',type=Path)
    inspect(p.parse_args().evidence_dir)
