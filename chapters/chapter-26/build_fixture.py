#!/usr/bin/env python3
"""Build deterministic, fictional VERIQTA Case File 003 evidence (no network)."""
import json, hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
D=P/'evidence'
D.mkdir(exist_ok=True)
if any(D.iterdir()):
    raise SystemExit('Refusing to overwrite existing synthetic evidence')
def r(source,event_id,time,event,**kw):
    return dict(source=source,event_id=event_id,time=f'2026-10-14T{time}Z',environment='prod',event=event,**kw)
rows={
 'gateway':[
 r('gateway','gw-2601','14:06:12.300','request_completed',request_id='req-2609',operation_id='pay-2609',route='POST /payments',status=503),
 r('gateway','gw-2602','14:06:12.650','request_completed',request_id='req-2610',operation_id='pay-2610',route='POST /payments',status=503),
 r('gateway','gw-2603','14:06:16.900','request_completed',request_id='req-2611',operation_id='pay-2611',route='POST /payments',status=201),
 r('gateway','gw-2604','14:06:12.700','request_completed',request_id='req-health',operation_id='health-26',route='GET /ready',status=200)],
 'application':[
 r('payment-api','app-2601','14:06:11.000','payment_started',request_id='req-2609',operation_id='pay-2609',instance='payments-api-2'),
 r('payment-api','app-2602','14:06:12.100','pool_acquire_timeout',request_id='req-2609',operation_id='pay-2609',pool='payments-primary',wait_ms=1000,connection_acquired=False),
 r('payment-api','app-2603','14:06:12.200','payment_failed',request_id='req-2609',operation_id='pay-2609',response_status=503),
 r('payment-api','app-2604','14:06:11.350','payment_started',request_id='req-2610',operation_id='pay-2610',instance='payments-api-2'),
 r('payment-api','app-2605','14:06:12.450','pool_acquire_timeout',request_id='req-2610',operation_id='pay-2610',pool='payments-primary',wait_ms=1000,connection_acquired=False),
 r('payment-api','app-2606','14:06:12.550','payment_failed',request_id='req-2610',operation_id='pay-2610',response_status=503),
 r('payment-api','app-2607','14:06:16.100','payment_started',request_id='req-2611',operation_id='pay-2611',instance='payments-api-2'),
 r('payment-api','app-2608','14:06:16.400','pool_acquire_succeeded',request_id='req-2611',operation_id='pay-2611',pool='payments-primary',wait_ms=12,connection_acquired=True),
 r('payment-api','app-2609','14:06:16.780','payment_committed',request_id='req-2611',operation_id='pay-2611',response_status=201)],
 'pool':[
 r('payment-pool','pool-2601','14:06:11.700','pool_snapshot',pool='payments-primary',instance='payments-api-2',configured_max=4,checked_out=4,idle=0,pending=2),
 r('payment-pool','pool-2602','14:06:16.300','pool_snapshot',pool='payments-primary',instance='payments-api-2',configured_max=4,checked_out=1,idle=3,pending=0)],
 'checkout':[
 r('payment-api','hold-2601','14:06:08.100','connection_borrowed',operation_id='batch-2601',connection_id='conn-a',instance='payments-api-2'),
 r('payment-api','hold-2602','14:06:08.140','connection_borrowed',operation_id='batch-2602',connection_id='conn-b',instance='payments-api-2'),
 r('payment-api','hold-2603','14:06:08.170','connection_borrowed',operation_id='batch-2603',connection_id='conn-c',instance='payments-api-2'),
 r('payment-api','hold-2604','14:06:08.210','connection_borrowed',operation_id='batch-2604',connection_id='conn-d',instance='payments-api-2'),
 r('payment-api','hold-2605','14:06:09.010','risk_call_started',operation_id='batch-2601',connection_id='conn-a',risk_request_id='risk-2601',connection_still_borrowed=True),
 r('payment-api','hold-2606','14:06:09.020','risk_call_started',operation_id='batch-2602',connection_id='conn-b',risk_request_id='risk-2602',connection_still_borrowed=True),
 r('payment-api','hold-2607','14:06:09.030','risk_call_started',operation_id='batch-2603',connection_id='conn-c',risk_request_id='risk-2603',connection_still_borrowed=True),
 r('payment-api','hold-2608','14:06:09.040','risk_call_started',operation_id='batch-2604',connection_id='conn-d',risk_request_id='risk-2604',connection_still_borrowed=True),
 r('payment-api','hold-2609','14:06:14.100','connection_returned',operation_id='batch-2601',connection_id='conn-a'),
 r('payment-api','hold-2610','14:06:14.130','connection_returned',operation_id='batch-2602',connection_id='conn-b'),
 r('payment-api','hold-2611','14:06:14.160','connection_returned',operation_id='batch-2603',connection_id='conn-c'),
 r('payment-api','hold-2612','14:06:14.200','connection_returned',operation_id='batch-2604',connection_id='conn-d')],
 'risk':[
 r('risk-service','risk-ev-2601','14:06:09.120','risk_request_accepted',risk_request_id='risk-2601',operation_id='batch-2601'),
 r('risk-service','risk-ev-2602','14:06:09.140','risk_request_accepted',risk_request_id='risk-2602',operation_id='batch-2602'),
 r('risk-service','risk-ev-2603','14:06:09.160','risk_request_accepted',risk_request_id='risk-2603',operation_id='batch-2603'),
 r('risk-service','risk-ev-2604','14:06:09.180','risk_request_accepted',risk_request_id='risk-2604',operation_id='batch-2604'),
 r('risk-service','risk-ev-2605','14:06:13.800','risk_response_sent',risk_request_id='risk-2601',operation_id='batch-2601',status=200),
 r('risk-service','risk-ev-2606','14:06:13.830','risk_response_sent',risk_request_id='risk-2602',operation_id='batch-2602',status=200),
 r('risk-service','risk-ev-2607','14:06:13.860','risk_response_sent',risk_request_id='risk-2603',operation_id='batch-2603',status=200),
 r('risk-service','risk-ev-2608','14:06:13.900','risk_response_sent',risk_request_id='risk-2604',operation_id='batch-2604',status=200)],
 'database':[
 r('postgres-audit','db-2601','14:06:11.800','database_snapshot',instance='veriqta-db-01',scope='sampled_backends',sampled_sessions=4,active_queries=0,idle_sessions=4,wait_event_type='Client',wait_event='ClientRead'),
 r('postgres-audit','db-2602','14:06:12.000','connection_probe',instance='veriqta-db-01',outcome='success',scope='one_probe'),
 r('postgres-audit','db-2603','14:06:12.400','statement_observed',instance='veriqta-db-01',operation_id='unrelated-report',statement_class='SELECT',duration_ms=18)],
 'changes':[
 r('change-registry','chg-2601','14:00:00.000','release_record',revision='rev-2603',component='payment-api',change='risk_client_retry_policy',scope='release_note_only'),
 r('change-registry','chg-2602','14:06:15.000','action_lookup',result='no_matching_manual_action',scope='registered_actions_between_14:05_and_14:06:15')]
}
for f,content in rows.items():
    (D/(f+'.jsonl')).write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in content))
(P/'evidence.sha256').write_text(''.join(hashlib.sha256((D/(f+'.jsonl')).read_bytes()).hexdigest()+'  evidence/'+f+'.jsonl\n' for f in sorted(rows)))
print('files',len(rows),'records',sum(len(v) for v in rows.values()))
