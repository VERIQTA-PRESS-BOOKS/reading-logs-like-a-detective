#!/usr/bin/env python3
"""Build a deterministic, synthetic four-source correlation exercise. Not a live incident."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
PROD_TRACE = '11111111111111111111111111111111'
STAGING_TRACE = '22222222222222222222222222222222'
# time, env, service, request, trace, job, event, status, order
SOURCES = {
    'gateway.jsonl': [
        ('14:00:00.000','prod','nginx','req-8707',PROD_TRACE,None,'http_request_received',None,None),
        ('14:00:00.050','prod','nginx','req-8707',PROD_TRACE,None,'http_response_sent',201,None),
        ('14:00:00.090','staging','nginx','req-8707',STAGING_TRACE,None,'http_response_sent',503,None),
    ],
    'orders-api.jsonl': [
        ('14:00:00.010','prod','orders-api','req-8707',PROD_TRACE,None,'order_received',None,None),
        ('14:00:00.035','prod','orders-api','req-8707',PROD_TRACE,None,'order_committed',None,'ord-9001'),
        ('14:00:00.040','prod','orders-api','req-8707',PROD_TRACE,'job-482','job_enqueued',None,None),
        ('14:00:00.046','prod','orders-api','req-8707',PROD_TRACE,None,'response_prepared',201,None),
        ('14:00:00.085','staging','orders-api','req-8707',STAGING_TRACE,None,'inventory_timeout',None,None),
    ],
    'worker.jsonl': [
        ('14:00:00.056','prod','notification-worker',None,None,'job-482','job_dequeued',None,None),
        ('14:00:00.075','prod','notification-worker',None,None,'job-482','notification_failed',None,None),
        ('14:00:00.088','prod','notification-worker',None,None,'job-483','notification_processed',None,None),
    ],
    'synthetic-db-audit.jsonl': [
        ('14:00:00.027','prod','postgres',None,None,None,'insert_attempted',None,'ord-9001'),
        ('14:00:00.032','prod','postgres',None,None,None,'transaction_committed',None,'ord-9001'),
    ],
}

def record(row):
    time, env, service, request, trace, job, event, status, order = row
    output = {'timestamp': '2026-10-14T'+time+'Z', 'environment':env,'service':service,'event':event}
    for key,value in [('request_id',request),('trace_id',trace),('job_id',job),('status',status),('order_id',order)]:
        if value is not None: output[key]=value
    return output

def main():
    if ROOT.exists():
        raise SystemExit('Evidence exists. Preserve it rather than overwrite.')
    ROOT.mkdir(parents=True)
    for name, events in SOURCES.items():
        with (ROOT/name).open('w',encoding='utf-8') as output:
            for event in events:
                output.write(json.dumps(record(event),separators=(',',':'))+'\n')
    print('evidence_files=4 records='+str(sum(len(x) for x in SOURCES.values())))

if __name__=='__main__':
    main()
