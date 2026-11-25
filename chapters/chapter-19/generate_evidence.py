#!/usr/bin/env python3
"""Synthetic cross-service observations; originals never overwritten."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'
BASE='2026-10-14T14:22:00.'
TRACE='4bf92f3577b34da6a3ce929d0e0e4736'
PARENTS={'att-1':'00f067aa0ba902b7','att-2':'00f067aa0ba902b8'}
KEYS={'att-1':'reserve-1901-A','att-2':'reserve-1901-B'}

def record(ms,source,event,attempt_id=None,**extra):
    r=dict(time=f'{BASE}{ms:03d}Z',source=source,event=event,operation_id='op-1901',order_id='ORD-1901')
    if attempt_id:
        r.update(attempt_id=attempt_id,idempotency_key=KEYS[attempt_id],traceparent=f'00-{TRACE}-{PARENTS[attempt_id]}-01',request_fingerprint='reserve:ORD-1901:sku-7:qty-1',tenant='tenant-veriqta')
    r.update(extra);return r
DATA={
 'caller.jsonl':[
  record(10,'orders-api','request_sent','att-1',timeout_ms=400),
  record(410,'orders-api','attempt_timeout','att-1',elapsed_ms=400),
  record(430,'orders-api','retry_started',previous_attempt='att-1',next_attempt='att-2',reason='client_deadline_exceeded'),
  record(450,'orders-api','request_sent','att-2',timeout_ms=400),
  record(610,'orders-api','response_received','att-2',status=201,reservation_id='res-1901-B'),
  record(615,'orders-api','operation_observation',status='response_received_on_attempt_2')],
 'callee.jsonl':[
  record(40,'inventory','request_received','att-1'),
  record(200,'inventory','reservation_committed','att-1',reservation_id='res-1901-A',db_commit_ack=True),
  record(480,'inventory','request_received','att-2'),
  record(540,'inventory','response_write_attempted','att-1',status=201),
  record(570,'inventory','reservation_committed','att-2',reservation_id='res-1901-B',db_commit_ack=True),
  record(600,'inventory','response_write_attempted','att-2',status=201)],
 'context.jsonl':[
  dict(record(300,'inventory','health_ok'),operation_id='health-probe',order_id='none'),
  dict(record(510,'inventory','reservation_committed','att-1',reservation_id='res-other'),operation_id='op-unrelated',order_id='ORD-other')]
}
def main():
    if ROOT.exists():raise SystemExit('evidence/ exists; do not overwrite originals')
    ROOT.mkdir()
    for name,items in DATA.items():
        with (ROOT/name).open('w',encoding='utf-8') as f:
            for r in items:f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
    print('files=%d records=%d'%(len(DATA),sum(map(len,DATA.values()))))
if __name__=='__main__':main()
