#!/usr/bin/env python3
"""Validate synthetic JSONL and report candidate links without manufacturing timeline duplicates."""
import json
import sys
from pathlib import Path

FILES=('gateway.jsonl','orders-api.jsonl','worker.jsonl','synthetic-db-audit.jsonl')

def load(root):
    records=[]
    for name in FILES:
        with (root/name).open(encoding='utf-8') as stream:
            for number,line in enumerate(stream,1):
                try: value=json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f'{name}:{number}: invalid JSON: {exc.msg}') from exc
                if not isinstance(value,dict): raise ValueError(f'{name}:{number}: not an object')
                value['_source']=name
                value['_line']=number
                records.append(value)
    return records

def analyze(root):
    records=load(root)
    matches=[r for r in records if r.get('request_id')=='req-8707']
    prod=[r for r in matches if r.get('environment')=='prod']
    stage=[r for r in matches if r.get('environment')=='staging']
    traces={r['trace_id'] for r in prod if r.get('trace_id')}
    job=[r for r in records if r.get('job_id')=='job-482' and r.get('environment')=='prod']
    unique={(r['_source'],r['_line']):r for r in prod+job}
    audit=[r for r in records if r['_source']=='synthetic-db-audit.jsonl']
    by_event={r['event']:r for r in prod+audit}
    if by_event['transaction_committed']['timestamp'] >= by_event['order_committed']['timestamp']:
        raise ValueError('commit chronology invalid')
    actual=(len(records),len(matches),len(prod),len(stage),len(traces),len(job),len(unique))
    expected=(13,8,6,2,1,3,8)
    if actual != expected: raise ValueError(f'counts {actual} do not match {expected}')
    for name,value in zip(('source_records','request_id_matches','production_request_matches','staging_request_matches','production_trace_ids','production_job_matches','unique_timeline_records'),actual):
        print(f'{name}={value}')
    print('timeline: unique source positions, sorted using synthetic UTC event timestamps')
    for rec in sorted(unique.values(),key=lambda r:(r['timestamp'],r['_source'],r['_line'])):
        print(f"{rec['timestamp']} {rec['service']} {rec['event']} {rec['_source']}:{rec['_line']}")

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: python3 correlate.py EVIDENCE_DIRECTORY')
    analyze(Path(sys.argv[1]))
