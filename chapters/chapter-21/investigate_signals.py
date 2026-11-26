#!/usr/bin/env python3
"""Analyze synthetic log-led evidence without confusing valid changes with malformed records."""
import argparse, json, re
from datetime import datetime
from pathlib import Path
SCHEMA={
 'application.jsonl':{'receipts-api':{'request_received','queue_publish_ack','http_response'}},
 'trace.jsonl':{'trace-export':{'span'}},
 'metrics.jsonl':{'metric-snapshot':{'queue_metrics'}},
 'queue.jsonl':{'queue-admin':{'job_snapshot'}},
 'configuration.jsonl':{'config-audit':{'config_changed'},'worker-runtime':{'effective_config'}},
 'worker.jsonl':{'receipt-worker':{'consumer_connected','job_finished'}},
 'context.jsonl':{'email-worker':{'job_finished'}}}
VALID_STATES={'ready','running','completed','failed','delayed'}
def timestamp(s):
    if not isinstance(s,str) or not s.endswith('Z'):raise ValueError('UTC Z timestamp required')
    try: dt=datetime.fromisoformat(s.replace('Z','+00:00'))
    except ValueError as exc:raise ValueError('bad timestamp') from exc
    if not dt.utcoffset().total_seconds()==0:raise ValueError('non-UTC timestamp')
    return dt

def load(root):
    rows=[]
    for filename,sources in SCHEMA.items():
        try: lines=(root/filename).read_text(encoding='utf-8').splitlines()
        except OSError as exc: raise ValueError(f'missing source: {filename}') from exc
        for idx,line in enumerate(lines,1):
            try:
                r=json.loads(line)
                if not isinstance(r,dict) or r.get('kind') not in sources.get(r.get('source'),set()):raise ValueError('source/kind mismatch')
                r['_at']=timestamp(r['time']);r['_origin']=f'{filename}:{idx}';rows.append(r)
            except (ValueError,KeyError,TypeError) as exc:raise ValueError(f'{filename}:{idx}: {exc}') from exc
    return rows

def one(rows,kind,**fields):
    out=[r for r in rows if r['kind']==kind and all(r.get(k)==v for k,v in fields.items())]
    if len(out)!=1:raise ValueError(f'{kind} {fields}: expected one, got {len(out)}')
    return out[0]

def positive_int(v):return type(v) is int and v>=0

def evaluate(directory,job_id,queue):
    rows=load(directory)
    received=one(rows,'request_received',job_id=job_id)
    req=received.get('request_id');trace_id=received.get('trace_id')
    if not isinstance(req,str) or not req or not isinstance(trace_id,str) or not re.fullmatch('[0-9a-f]{32}',trace_id) or trace_id=='0'*32:raise ValueError('request/trace identity unavailable')
    ack=one(rows,'queue_publish_ack',job_id=job_id)
    response=one(rows,'http_response',job_id=job_id)
    if any(r.get('request_id')!=req or r.get('trace_id')!=trace_id for r in [ack,response]):raise ValueError('application request/trace mismatch')
    if ack.get('queue')!=queue or not positive_int(response.get('http_status')):raise ValueError('bad response or queue identity')
    if not received['_at']<=ack['_at']<=response['_at']:raise ValueError('application timeline contradicted')
    snap=one(rows,'job_snapshot',job_id=job_id,queue=queue)
    if snap.get('state') not in VALID_STATES:raise ValueError('unknown queue state')
    if timestamp(snap.get('enqueued_at'))!=ack['_at'] or snap['_at']<ack['_at']:raise ValueError('queue enqueue/snapshot chronology conflict')
    metrics=sorted([r for r in rows if r['kind']=='queue_metrics' and r.get('queue')==queue],key=lambda r:r['_at'])
    if len(metrics)!=2 or metrics[0]['_at']>=metrics[1]['_at']:raise ValueError('two ordered metrics expected')
    before,after=metrics
    if not (before['_at']<=received['_at']<=after['_at'] and after['_at']==snap['_at']):raise ValueError('metrics not aligned with incident')
    for r in metrics:
        if any(not positive_int(r.get(k)) for k in ['ready_jobs','oldest_ready_age_seconds','submitted_total','completed_total']):raise ValueError('invalid metrics')
        if r.get('scope')!='queue' or not isinstance(r.get('series_id'),str) or not isinstance(r.get('counter_generation'),str):raise ValueError('metric identity incomplete')
    if before['series_id']!=after['series_id'] or before['counter_generation']!=after['counter_generation']:raise ValueError('metric series or reset identity changed')
    # No counter reset reported for this generation; lower values are contradictory.
    if after['submitted_total']<before['submitted_total'] or after['completed_total']<before['completed_total']:raise ValueError('counter decrease without reset record')
    change=one(rows,'config_changed',queue=queue,field='worker_concurrency')
    effective=one(rows,'effective_config',queue=queue,field='worker_concurrency')
    if any(not positive_int(r.get(k)) or r[k]<1 for r,k in [(change,'old_value'),(change,'new_value'),(effective,'value')]):raise ValueError('invalid worker concurrency')
    if change.get('instance')!=effective.get('instance') or change.get('revision')!=effective.get('revision') or change['new_value']!=effective['value']:raise ValueError('effective worker configuration mismatch')
    if not change['_at']<=effective['_at']<=snap['_at']:raise ValueError('effective configuration chronology incorrect')
    parents=[r for r in rows if r['kind']=='span' and r.get('trace_id')==trace_id and r.get('parent_span_id') is None and r.get('request_id')==req]
    root=one(parents,'span',name='POST /receipts')
    child=one(rows,'span',name='queue.publish',trace_id=trace_id,job_id=job_id,request_id=req)
    spans=[r for r in rows if r['kind']=='span']
    keys=[(r.get('trace_id'),r.get('span_id')) for r in spans]
    if len(set(keys))!=len(keys):raise ValueError('duplicate span identity')
    for s in spans:
        if not isinstance(s.get('trace_id'),str) or not re.fullmatch('[0-9a-f]{32}',s['trace_id']):raise ValueError('invalid trace ID')
        if not isinstance(s.get('span_id'),str) or not re.fullmatch('[0-9a-f]{16}',s['span_id']) or s['span_id']=='0'*16:raise ValueError('invalid span ID')
        if timestamp(s['start'])>timestamp(s['end']):raise ValueError('negative span duration')
    if child.get('parent_span_id')!=root.get('span_id') or child.get('span_id')==root.get('span_id'):raise ValueError('span parent mismatch')
    if not timestamp(root['start'])<=timestamp(child['start'])<=timestamp(child['end'])<=timestamp(root['end']):raise ValueError('child span outside root time')
    if not root['_at']<=received['_at']<=response['_at']<=timestamp(root['end']):raise ValueError('trace and application chronology mismatch')
    completed=[r for r in rows if r['kind']=='job_finished' and r.get('job_id')==job_id and r.get('queue')==queue]
    before_snapshot=[r for r in completed if r['_at']<snap['_at']]
    after_snapshot=[r for r in completed if r['_at']>snap['_at']]
    ambiguous=[r for r in completed if r['_at']==snap['_at']]
    # Earlier completion may precede a valid requeue; don't invent the transition.
    history='BEFORE_SNAPSHOT_NEEDS_REQUEUE_EVIDENCE' if before_snapshot else 'AFTER_SNAPSHOT_REPORTED' if after_snapshot else 'SAME_TIMESTAMP_ORDER_UNKNOWN' if ambiguous else 'NO_COMPLETION_RECORD'
    ready_change=after['ready_jobs']-before['ready_jobs']
    print(f'raw_records={len(rows)} job={job_id} queue={queue}')
    print(f'api_response={response["http_status"]} enqueue_ack=OBSERVED queue_state_at_snapshot={snap["state"]}')
    print(f'ready_jobs={before["ready_jobs"]}->{after["ready_jobs"]} oldest_ready_age_seconds={before["oldest_ready_age_seconds"]}->{after["oldest_ready_age_seconds"]}')
    print(f'submitted_counter_change={after["submitted_total"]-before["submitted_total"]} completed_counter_change={after["completed_total"]-before["completed_total"]}')
    print(f'worker_concurrency_changed={change["old_value"]}->{effective["value"]} revision={effective["revision"]} instance={effective["instance"]}')
    print('trace_correlation=REQUEST_AND_PUBLISH_SPANS; CONSUMER_OUTCOME_NOT_RECORDED_IN_TRACE')
    print(f'completion_log_relation={history}')
    print('supported_finding='+('JOB_READY_AT_SNAPSHOT; ' if snap['state']=='ready' else f'JOB_{snap["state"].upper()}_AT_SNAPSHOT; ')+('READY_POPULATION_INCREASED' if ready_change>0 else 'READY_POPULATION_NOT_INCREASED'))
    print('configuration_change_as_root_cause=NOT_ESTABLISHED')
    print('actual_final_receipt_delivery=UNKNOWN')
    return {'raw':len(rows),'state':snap['state'],'ready_delta':ready_change,'completion_relation':history}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence_dir',type=Path);p.add_argument('--job-id',default='receipt-2107');p.add_argument('--queue',default='receipts-priority')
    args=p.parse_args();evaluate(args.evidence_dir,args.job_id,args.queue)
