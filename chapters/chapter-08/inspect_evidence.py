#!/usr/bin/env python3
"""Check structural facts and uncertainty intervals without inventing events."""
import json
import sys
from datetime import datetime,timedelta
from pathlib import Path

FILES=('gateway.jsonl','orders-api.jsonl','inventory-service.jsonl')

def instant(value):
    return datetime.fromisoformat(value.replace('Z','+00:00'))

def load(root):
    out=[]
    for name in FILES:
        with (root/name).open(encoding='utf-8') as handle:
            for index,line in enumerate(handle,1):
                try: item=json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f'{name}:{index}: invalid JSON: {exc.msg}') from exc
                if not isinstance(item,dict): raise ValueError(f'{name}:{index}: JSON object required')
                instant(item['timestamp'])
                out.append((name,index,item))
    return out

def main(root):
    items=load(root)
    records=[r for _,_,r in items]
    target=[r for r in records if r.get('request_id')=='req-8819']
    op=[r for r in records if r.get('operation_id')=='reserve-8819']
    events={(r['service'],r['event']):r for r in records}
    received=events['inventory-service','reservation_received']
    finished=events['inventory-service','reservation_completed']
    estimate=events['clock-comparison-agent','clock_offset_estimate']
    abandoned=events['orders-api','request_abandoned']
    elapsed=round((instant(finished['timestamp'])-instant(received['timestamp'])).total_seconds()*1000)
    relative=instant(finished['timestamp'])-timedelta(milliseconds=estimate['offset_ms'])
    low=relative-timedelta(milliseconds=estimate['uncertainty_ms'])
    high=relative+timedelta(milliseconds=estimate['uncertainty_ms'])
    overlap=low<=instant(abandoned['timestamp'])<=high
    values=(len(items),len(target),len(op),elapsed,finished['elapsed_ms'],overlap)
    expected=(10,5,3,450,450,True)
    if values!=expected: raise ValueError(f'Unexpected facts: {values} expected {expected}')
    for k,v in zip(('source_records','request_matches','operation_matches','inventory_elapsed_ms','inventory_reported_ms','conditional_intervals_overlap'),values):
        print(f'{k}={v}')
    print(f'conditional_completion_interval={low.isoformat()} to {high.isoformat()}')
    print('offset_measurement_verified=False')
    print('execution_root_cause=UNDETERMINED')

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: python3 inspect_evidence.py EVIDENCE_DIRECTORY')
    main(Path(sys.argv[1]))
