#!/usr/bin/env python3
"""Analyze synthetic JSON log times. Bounds are conditional, not validated clock accuracy."""
import argparse
import json
from pathlib import Path
from datetime import datetime,timedelta

def moment(value):
    return datetime.fromisoformat(value.replace('Z','+00:00'))

def load(path):
    result=[]
    with path.open(encoding='utf-8') as stream:
        for line_no,line in enumerate(stream,1):
            try:
                record=json.loads(line)
            except json.JSONDecodeError as err:
                raise ValueError(f'{path.name}:{line_no}: {err.msg}') from err
            if not isinstance(record,dict):
                raise ValueError(f'{path.name}:{line_no}: JSON object required')
            result.append(record)
    return result

def analyze(root, request_id):
    gateway=load(root/'nginx-access.jsonl')
    app=load(root/'orders-api.jsonl')
    comparisons=load(root/'clock-comparison.jsonl')
    gateway_end=next((r for r in gateway if r.get('request_id')==request_id and r.get('event')=='request_logged'),None)
    app_items=[r for r in app if r.get('request_id')==request_id]
    prepared=next((r for r in app_items if r.get('event')=='response_prepared'),None)
    if not gateway_end or not prepared:
        raise ValueError('Target response-prepared and gateway-completion records required')
    subject=prepared['host']
    reference=gateway_end['host']
    event=moment(prepared['timestamp'])
    candidate=[]
    ignored=[]
    for row in comparisons:
        if row.get('subject')!=subject or row.get('reference')!=reference:
            ignored.append((row.get('measurement_id'),'clock-identity-mismatch'));continue
        sample=moment(row['reference_timestamp'])
        if row.get('measurement_id') not in ('before','after'):
            ignored.append((row.get('measurement_id'),'not-incident-bracket'));continue
        candidate.append((row,sample))
    if len(candidate)!=2:
        raise ValueError('Two compatible incident-bracketing measurements required')
    candidate.sort(key=lambda x:x[1])
    if not(candidate[0][1] <= moment(gateway_end['timestamp']) <= candidate[1][1]):
        raise ValueError('Reference event is not bracketed by estimates')
    low=max(row['offset_ms']-row['bound_ms'] for row,_ in candidate)
    high=min(row['offset_ms']+row['bound_ms'] for row,_ in candidate)
    if low>high:
        raise ValueError('Comparison bounds conflict; no common offset interval')
    earliest=event-timedelta(milliseconds=high)
    latest=event-timedelta(milliseconds=low)
    gtime=moment(gateway_end['timestamp'])
    if latest < gtime: order='APPLICATION_BEFORE_GATEWAY'
    elif earliest > gtime: order='APPLICATION_AFTER_GATEWAY'
    else: order='UNRESOLVED_OVERLAP'
    print(f'gateway_matches={sum(r.get("request_id")==request_id for r in gateway)}')
    print(f'application_matches={len(app_items)}')
    print(f'offset_range_ms=[{low},{high}]')
    print('conditional_prepared_interval='+earliest.strftime('%H:%M:%S.%f')[:-3]+'..'+latest.strftime('%H:%M:%S.%f')[:-3])
    print('gateway_record='+gtime.strftime('%H:%M:%S.%f')[:-3])
    print('conditional_order='+order)
    print('ignored_comparisons='+','.join(f'{n}:{reason}' for n,reason in ignored))
    print('historical_clock_accuracy=NOT_VERIFIED')
    print('http_504_root_cause=UNDETERMINED')
    return order

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('evidence_dir',type=Path)
    parser.add_argument('--request-id',default='req-8917')
    args=parser.parse_args()
    analyze(args.evidence_dir,args.request_id)
