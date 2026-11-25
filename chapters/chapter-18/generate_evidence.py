#!/usr/bin/env python3
"""Generate original synthetic VERIQTA cross-system logs; refuse overwrite."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent / 'evidence'
SERVER = 'veriqta-pg-primary-01'
S = {'4210':'671e.1072','4311':'671e.10d7','4312':'671e.10d8'}
B = '2026-10-14T09:41:'
def e(t, source, event, **kw):
    return dict(time=B+t+'Z', source=source, event=event, **kw)
def pg(t, source, event, pid, **kw):
    return e(t, source, event, server_id=SERVER, pid=pid,
             session_id=S[str(pid)], backend_start='2026-10-14T09:30:00Z', **kw)
DATA = {
 'app.jsonl': [
  e('00.000','orders-api','pool_checkout', request_id='req-a', pool='orders-primary',handle='conn-a',server_id=SERVER,backend_pid=4311,session_id=S['4311'],backend_start='2026-10-14T09:30:00Z'),
  e('01.000','orders-api','pool_checkout', request_id='req-b', pool='orders-primary',handle='conn-b',server_id=SERVER,backend_pid=4312,session_id=S['4312'],backend_start='2026-10-14T09:30:00Z'),
  e('03.000','orders-api','acquire_started',request_id='req-c',pool='orders-primary',acquisition_id='acq-018-c'),
  e('05.000','orders-api','acquire_timeout',request_id='req-c',pool='orders-primary',acquisition_id='acq-018-c',wait_ms=2000)
 ],
 'pool.jsonl': [
  e('04.000','orders-pool','pool_snapshot',pool='orders-primary',max_size=2,in_use=2,idle=0,pending=1,pending_ids=['acq-018-c'],occupied_handles=['conn-a','conn-b'],metric_scope='one-orders-api-process')
 ],
 'postgres-server.jsonl': [
  pg('02.000','postgres-server','lock_wait',4311,lock_target='transactionid:8124',wait_ms=1000,message='process 4311 still waiting for ShareLock on transaction 8124 after 1000.000 ms; process holding lock: 4210'),
  pg('02.500','postgres-server','lock_wait',4312,lock_target='transactionid:8124',wait_ms=1000,message='process 4312 still waiting for ShareLock on transaction 8124 after 1000.000 ms; process holding lock: 4210')
 ],
 'pg-activity.jsonl': [
  pg('04.000','pg_stat_activity','backend_state',4210,state='idle in transaction',wait_type='Client',wait_event='ClientRead',snapshot_id='snap-018-04'),
  pg('04.000','pg_stat_activity','backend_state',4311,state='active',wait_type='Lock',wait_event='transactionid',snapshot_id='snap-018-04'),
  pg('04.000','pg_stat_activity','backend_state',4312,state='active',wait_type='Lock',wait_event='transactionid',snapshot_id='snap-018-04')
 ],
 'pg-blockers.jsonl': [
  pg('04.000','pg_blocking_pids','blocking_result',4311,blocked_by=[4210],snapshot_id='snap-018-04'),
  pg('04.000','pg_blocking_pids','blocking_result',4312,blocked_by=[4210],snapshot_id='snap-018-04')
 ],
 'context.jsonl': [
  e('04.000','health','select_one_ok',server_id=SERVER,backend_pid=4999),
  e('04.200','inventory-worker','query_error',server_id=SERVER,backend_pid=5222)
 ]
}
def main():
    if ROOT.exists(): raise SystemExit('evidence/ exists: preserve originals')
    ROOT.mkdir()
    for name, rows in DATA.items():
        with (ROOT/name).open('w',encoding='utf-8') as f:
            for row in rows: f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
    print('files=%d records=%d'%(len(DATA),sum(map(len,DATA.values()))))
if __name__=='__main__': main()
