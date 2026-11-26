#!/usr/bin/env python3
"""Fixed fixture, invalid mutations and valid alternative chronology tests."""
from pathlib import Path
import contextlib,copy,io,json,tempfile
from investigate_signals import evaluate,SCHEMA
BASE=Path(__file__).resolve().parent/'evidence'
def source():return {name:[json.loads(x) for x in (BASE/name).read_text().splitlines()] for name in SCHEMA}
def run(data):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        for name,rows in data.items():(d/name).write_text(''.join(json.dumps(r)+'\n' for r in rows))
        with contextlib.redirect_stdout(io.StringIO()):return evaluate(d,'receipt-2107','receipts-priority')
def reject(name,mutate):
    data=source();mutate(data)
    try:run(data)
    except ValueError:print('negative/'+name+'=PASS');return
    raise AssertionError(name+' incorrectly accepted')
def accept(name,mutate,expected):
    data=source();mutate(data);out=run(data)
    if not expected(out):raise AssertionError(name+' incorrect classification')
    print('positive/'+name+'=PASS')
a=run(source());assert (a['raw'],a['state'],a['ready_delta'])==(14,'ready',66)
print('fixed_fixture=PASS')
reject('wrong_request',lambda d:d['application.jsonl'][1].update(request_id='different'))
reject('wrong_trace',lambda d:d['trace.jsonl'][0].update(trace_id='b'*32))
reject('wrong_parent',lambda d:d['trace.jsonl'][1].update(parent_span_id='9'*16))
reject('duplicate_span_identity',lambda d:d['trace.jsonl'][1].update(span_id='1'*16))
reject('bad_child_interval',lambda d:d['trace.jsonl'][1].update(end='2026-10-14T14:02:02Z'))
reject('counter_decrease_same_series',lambda d:d['metrics.jsonl'][1].update(completed_total=1400))
reject('metric_series_mismatch',lambda d:d['metrics.jsonl'][1].update(series_id='other'))
reject('metric_scope_mismatch',lambda d:d['metrics.jsonl'][1].update(queue='other'))
reject('configuration_revision_mismatch',lambda d:d['configuration.jsonl'][1].update(revision='other'))
reject('duplicate_snapshot',lambda d:d['queue.jsonl'].append(copy.deepcopy(d['queue.jsonl'][0])))
reject('source_type_mismatch',lambda d:d['application.jsonl'][0].update(source='other'))
reject('queue_snapshot_before_enqueue',lambda d:d['queue.jsonl'][0].update(time='2026-10-14T14:01:59Z'))
accept('valid_later_completion',lambda d:d['worker.jsonl'].append(dict(time='2026-10-14T14:03:30Z',source='receipt-worker',kind='job_finished',job_id='receipt-2107',queue='receipts-priority',instance='veriqta-worker-02')),lambda x:x['completion_relation']=='AFTER_SNAPSHOT_REPORTED')
accept('valid_completed_state',lambda d:d['queue.jsonl'][0].update(state='completed'),lambda x:x['state']=='completed')
accept('valid_declining_backlog',lambda d:d['metrics.jsonl'][1].update(ready_jobs=4,oldest_ready_age_seconds=2),lambda x:x['ready_delta']==-1)
accept('prior_completion_requires_explanation',lambda d:d['worker.jsonl'].append(dict(time='2026-10-14T14:02:40Z',source='receipt-worker',kind='job_finished',job_id='receipt-2107',queue='receipts-priority',instance='veriqta-worker-02')),lambda x:x['completion_relation']=='BEFORE_SNAPSHOT_NEEDS_REQUEUE_EVIDENCE')
print('negative_tests=12/12 positive_tests=4/4')
