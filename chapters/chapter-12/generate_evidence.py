#!/usr/bin/env python3
"""Generate a synthetic request case and separate independent case; no overwrite."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent / 'evidence'

def event(t, service, name, *, level='INFO', env='prod', **extra):
    return {'timestamp': f'2026-10-14T{t}Z', 'environment':env,'service':service,'level':level,'event':name, **extra}

GUIDED={
 'gateway.jsonl':[
  event('12:00:00.100','nginx','request_accepted',request_id='req-1212'),
  event('12:00:00.850','nginx','request_finished',request_id='req-1212',status=503)],
 'orders-api.jsonl':[
  event('12:00:00.120','orders-api','request_received',request_id='req-1212'),
  event('12:00:00.160','orders-api','reservation_started',request_id='req-1212',operation_id='reserve-1212'),
  event('12:00:00.800','orders-api','reservation_call_failed',level='ERROR',request_id='req-1212',operation_id='reserve-1212',failure='deadline_exceeded'),
  event('12:00:00.810','orders-api','response_prepared',request_id='req-1212',status=503)],
 'inventory-service.jsonl':[
  event('12:00:00.180','inventory-service','reservation_received',operation_id='reserve-1212'),
  event('12:00:00.195','inventory-service','pool_acquire_started',operation_id='reserve-1212',pool_active=8,pool_limit=8,pool_waiters=3),
  event('12:00:00.750','inventory-service','pool_acquire_timeout',level='WARN',operation_id='reserve-1212',wait_ms=555),
  event('12:00:00.760','inventory-service','reservation_aborted',operation_id='reserve-1212',reason='pool_acquire_timeout'),
  event('12:00:00.761','inventory-service','reservation_received',operation_id='reserve-1212',env='staging',note='collision-test')],
 'notification-worker.jsonl':[
  event('12:00:00.050','notification-worker','delivery_failed',level='ERROR',job_id='job-other-12'),
  event('12:00:00.900','notification-worker','retry_scheduled',job_id='job-other-12')]
}
INDEPENDENT={
 'gateway.jsonl':[
  event('14:22:00.100','nginx','request_accepted',request_id='req-1299'),
  event('14:22:00.360','nginx','request_finished',request_id='req-1299',status=500)],
 'orders-api.jsonl':[
  event('14:21:58.100','orders-api','configuration_loaded',revision='cfg-28',serializer_mode='strict'),
  event('14:22:00.100','orders-api','request_received',request_id='req-1299'),
  event('14:22:00.160','orders-api','order_write_started',request_id='req-1299',operation_id='write-1299',idempotency_key='idem-1299'),
  event('14:22:00.300','orders-api','response_serialization_failed',level='ERROR',request_id='req-1299',exception_type='ValueError',field='order_result'),
  event('14:22:00.310','orders-api','response_fallback_prepared',request_id='req-1299',status=500)],
 'postgres-client.jsonl':[
  event('14:22:00.190','postgres-client','statement_dispatched',request_id='req-1299',operation_id='write-1299',idempotency_key='idem-1299'),
  event('14:22:00.250','postgres-client','statement_result_unknown',level='WARN',request_id='req-1299',operation_id='write-1299',reason='connection_lost',commit_outcome='unknown'),
  event('14:22:00.270','postgres-client','verification_unavailable',operation_id='write-1299',reason='read_path_unavailable')],
 'notification-worker.jsonl':[
  event('14:22:00.210','notification-worker','delivery_failed',level='ERROR',job_id='job-other-1299')]
}

def write_case(folder, mapping):
    folder.mkdir(parents=True)
    for name, rows in mapping.items():
        with (folder/name).open('w',encoding='utf-8') as stream:
            for row in rows: stream.write(json.dumps(row,separators=(',',':'))+'\n')
    return sum(map(len,mapping.values()))

def main():
    if ROOT.exists(): raise SystemExit('Evidence already exists: preserve sources before regenerating')
    print('guided_records=',write_case(ROOT/'guided',GUIDED))
    print('independent_records=',write_case(ROOT/'independent',INDEPENDENT))

if __name__=='__main__':main()
