#!/usr/bin/env python3
"""Generate original, synthetic cross-signal incident evidence. No live infrastructure."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parent / 'evidence'
T='2026-10-14T'
QUEUE='receipts-priority'
INSTANCE='veriqta-worker-02'
JOB='receipt-2107'
def record(t,source,kind,**kw):
    return dict(time=T+t+'Z',source=source,kind=kind,**kw)
DATA={
 'application.jsonl': [
    record('14:02:00.000','receipts-api','request_received',request_id='req-2107',job_id=JOB,trace_id='a'*32),
    record('14:02:00.040','receipts-api','queue_publish_ack',request_id='req-2107',job_id=JOB,queue=QUEUE,trace_id='a'*32),
    record('14:02:00.070','receipts-api','http_response',request_id='req-2107',job_id=JOB,http_status=202,trace_id='a'*32),
 ],
 'trace.jsonl': [
    record('14:02:00.000','trace-export','span',trace_id='a'*32,span_id='1'*16,parent_span_id=None,name='POST /receipts',start=T+'14:02:00.000Z',end=T+'14:02:00.070Z',status='UNSET',request_id='req-2107',job_id=JOB),
    record('14:02:00.020','trace-export','span',trace_id='a'*32,span_id='2'*16,parent_span_id='1'*16,name='queue.publish',start=T+'14:02:00.020Z',end=T+'14:02:00.050Z',status='UNSET',job_id=JOB,request_id='req-2107'),
 ],
 'metrics.jsonl': [
    record('14:01:30.000','metric-snapshot','queue_metrics',queue=QUEUE,ready_jobs=5,oldest_ready_age_seconds=3,submitted_total=8000,completed_total=1500,series_id='receipts-priority-fleet-v1',scope='queue',counter_generation='gen-2100'),
    record('14:03:00.000','metric-snapshot','queue_metrics',queue=QUEUE,ready_jobs=71,oldest_ready_age_seconds=83,submitted_total=8068,completed_total=1502,series_id='receipts-priority-fleet-v1',scope='queue',counter_generation='gen-2100'),
 ],
 'queue.jsonl': [
    record('14:03:00.000','queue-admin','job_snapshot',queue=QUEUE,job_id=JOB,state='ready',enqueued_at=T+'14:02:00.040Z'),
    record('14:03:00.000','queue-admin','job_snapshot',queue=QUEUE,job_id='receipt-unrelated',state='running',enqueued_at=T+'14:01:28.000Z'),
 ],
 'configuration.jsonl': [
    record('14:01:45.000','config-audit','config_changed',instance=INSTANCE,queue=QUEUE,field='worker_concurrency',old_value=8,new_value=1,revision='rev-2101'),
    record('14:02:20.000','worker-runtime','effective_config',instance=INSTANCE,queue=QUEUE,field='worker_concurrency',value=1,revision='rev-2101'),
 ],
 'worker.jsonl': [
    record('14:02:10.000','receipt-worker','consumer_connected',instance=INSTANCE,queue=QUEUE),
    record('14:02:50.000','receipt-worker','job_finished',instance=INSTANCE,queue=QUEUE,job_id='receipt-unrelated-2'),
 ],
 'context.jsonl': [
    record('14:02:15.000','email-worker','job_finished',queue='notifications',job_id='email-0099'),
 ]
}
def main():
    if ROOT.exists():
        raise SystemExit('Refusing to overwrite original evidence; use a clean directory.')
    ROOT.mkdir()
    for name,items in DATA.items():
        with (ROOT/name).open('w',encoding='utf-8') as fh:
            for item in items:fh.write(json.dumps(item,sort_keys=True,separators=(',',':'))+'\n')
    print(f'files={len(DATA)} records={sum(len(x) for x in DATA.values())}')
if __name__=='__main__':main()
