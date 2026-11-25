#!/usr/bin/env python3
"""Derive attempt outcomes from three synthetic cross-service log sources."""
import argparse,json,re
from datetime import datetime
from pathlib import Path
from collections import Counter
SOURCES={'caller.jsonl':('orders-api',{'request_sent','attempt_timeout','retry_started','response_received','operation_observation'}),'callee.jsonl':('inventory',{'request_received','reservation_committed','response_write_attempted'}),'context.jsonl':(None,{'health_ok','reservation_committed'})}
TRACE=re.compile(r'^00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$')
def error(m):raise ValueError(m)
def load(root):
    rows=[]
    for name,(source,events) in SOURCES.items():
        for n,line in enumerate((root/name).read_text(encoding='utf-8').splitlines(),1):
            try:
                r=json.loads(line)
                if not isinstance(r,dict) or r.get('event') not in events or (source and r.get('source')!=source):error('source/event mismatch')
                dt=datetime.fromisoformat(r['time'].replace('Z','+00:00'))
                if dt.tzinfo is None:error('missing time zone')
                r['_dt']=dt;r['_origin']=f'{name}:{n}'
                rows.append(r)
            except (ValueError,KeyError,TypeError) as exc:error(f'{name}:{n}: {exc}')
    return rows
def only(rows,label):
    if len(rows)!=1:error(f'{label}: expected one, found {len(rows)}')
    return rows[0]
def inspect(root):
    raw=load(root);rows=[x for x in raw if x.get('operation_id')=='op-1901' and x.get('order_id')=='ORD-1901']
    if len(rows)!=12:error('selected count ambiguous; unknown/extra operation records')
    if any(r['source'] not in ('orders-api','inventory') for r in rows):error('invalid source')
    send=[r for r in rows if r['event']=='request_sent']
    if len(send)!=2 or len({r.get('attempt_id') for r in send})!=2:error('attempt count/identity')
    traceids=[];keys=[];effects=[];receipts=[];timeouts=[]
    contract_fp='reserve:ORD-1901:sku-7:qty-1';tenant='tenant-veriqta'
    by_attempt={r['attempt_id']:r for r in send}
    for attempt,out in by_attempt.items():
        received=only([r for r in rows if r['event']=='request_received' and r.get('attempt_id')==attempt],f'{attempt} accepted')
        committed=only([r for r in rows if r['event']=='reservation_committed' and r.get('attempt_id')==attempt],f'{attempt} commit report')
        wrote=only([r for r in rows if r['event']=='response_write_attempted' and r.get('attempt_id')==attempt],f'{attempt} write report')
        for entry in (out,received,committed,wrote):
            if (entry.get('idempotency_key')!=out.get('idempotency_key') or entry.get('request_fingerprint')!=contract_fp or entry.get('tenant')!=tenant):error('idempotency/request propagation mismatch')
            match=TRACE.fullmatch(entry.get('traceparent',''))
            if not match:error('invalid traceparent')
            if entry.get('traceparent')!=out['traceparent']:error('propagated context differs within attempt')
        traceids.append(TRACE.fullmatch(out['traceparent']).group(1));keys.append(out['idempotency_key'])
        if not (out['_dt']<received['_dt']<committed['_dt']<wrote['_dt']):error('receiver chronology contradiction')
        if committed.get('db_commit_ack') is not True or not committed.get('reservation_id'):error('invalid commit instrumentation')
        effects.append(committed['reservation_id'])
        if out.get('timeout_ms')!=400:error('unexpected deadline; fixed teaching contract')
        receipts.extend([r for r in rows if r['event']=='response_received' and r.get('attempt_id')==attempt])
        timeouts.extend([r for r in rows if r['event']=='attempt_timeout' and r.get('attempt_id')==attempt])
    if len(set(traceids))!=1 or len(set(keys))!=2 or len(set(effects))!=2:error('trace/identity/effect inconsistency')
    if len(timeouts)!=1 or len(receipts)!=1:error('expected one timeout, one response')
    tout=timeouts[0];sent=by_attempt[tout['attempt_id']]
    if type(tout.get('elapsed_ms')) is not int or int((tout['_dt']-sent['_dt']).total_seconds()*1000)!=tout['elapsed_ms'] or tout['elapsed_ms']!=sent['timeout_ms']:error('timeout duration')
    retry=only([r for r in rows if r['event']=='retry_started'],'retry event')
    if retry.get('previous_attempt')!=tout['attempt_id'] or retry.get('next_attempt')!=receipts[0]['attempt_id']:error('retry link')
    if not tout['_dt']<retry['_dt']<by_attempt[receipts[0]['attempt_id']]['_dt']<receipts[0]['_dt']:error('retry/receipt order')
    second=only([r for r in rows if r['event']=='reservation_committed' and r.get('attempt_id')==receipts[0]['attempt_id']],'second reported commit')
    if receipts[0].get('reservation_id')!=second['reservation_id'] or receipts[0].get('status')!=201:error('response contradiction')
    if len([r for r in rows if r['event']=='operation_observation'])!=1:error('operation observation count')
    print(f'raw_records={len(raw)} selected_records={len(rows)}')
    print('logical_operation=op-1901 outbound_attempts=2')
    print('client_timeouts=1 client_responses=1')
    print('callee_commit_reports=2 distinct_reservation_ids=2')
    print('first_response_delivery=UNCONFIRMED')
    print('durable_inventory_state=NOT_INDEPENDENTLY_VERIFIED')
    print('origin_of_key_change=UNDETERMINED')
    return {'records':len(raw),'effects':effects}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence_dir',type=Path);inspect(p.parse_args().evidence_dir)
