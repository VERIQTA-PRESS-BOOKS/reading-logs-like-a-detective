#!/usr/bin/env python3
"""Analyze bounded synthetic log populations; distinguish source events from deliveries."""
import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

WINDOW_START = {'baseline': datetime(2026,10,14,9,tzinfo=timezone.utc),
                'current': datetime(2026,10,14,10,tzinfo=timezone.utc)}
ROUTES = ('standard','priority')

def parse_time(raw):
    if not isinstance(raw,str) or not raw.endswith('Z'):
        raise ValueError('Expected UTC timestamp with Z suffix')
    try:
        moment = datetime.fromisoformat(raw.replace('Z','+00:00'))
    except ValueError as exc:
        raise ValueError(f'Invalid timestamp: {raw}') from exc
    return moment

def load(path):
    with path.open(encoding='utf-8') as source:
        for number,line in enumerate(source,1):
            try: row=json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f'{path.name}:{number} invalid JSON') from exc
            if not isinstance(row,dict): raise ValueError(f'{path.name}:{number} object expected')
            yield row

def validate(row, name, event):
    if row.get('service')!=name or row.get('event')!=event or row.get('environment')!='prod' or row.get('schema_version')!=1:
        raise ValueError(f'Unexpected source, event, environment or schema version: {name}')

def window_of(timestamp):
    for name,start in WINDOW_START.items():
        if start <= timestamp < start.replace(hour=start.hour+1):
            return name
    raise ValueError('Event time outside specified observation windows')

def summarize(root):
    totals=Counter(); failures=Counter(); event_ids=set(); requests=set()
    for r in load(root/'gateway.jsonl'):
        validate(r,'nginx','request_finished')
        w=window_of(parse_time(r['timestamp']))
        if r.get('window')!=w or r.get('route_class') not in ROUTES:
            raise ValueError('Gateway time/window/route conflict')
        if type(r.get('status')) is not int or r['status'] not in (200,503):
            raise ValueError('Unsupported synthetic HTTP status')
        event_id=r.get('event_id'); request_id=r.get('request_id')
        if not isinstance(event_id,str) or not event_id or event_id in event_ids:
            raise ValueError('Duplicate/invalid source event ID')
        if not isinstance(request_id,str) or not request_id or request_id in requests:
            raise ValueError('Duplicate/invalid request ID')
        event_ids.add(event_id); requests.add(request_id)
        totals[w,r['route_class']]+=1
        failures[w,r['route_class']]+=int(r['status']==503)
    worker=Counter(); jobs=set()
    for r in load(root/'notification-worker.jsonl'):
        validate(r,'notification-worker','retry_failed')
        w=window_of(parse_time(r['timestamp']))
        if r.get('window')!=w or r.get('level')!='ERROR':
            raise ValueError('Worker window or severity mismatch')
        if not isinstance(r.get('job_id'),str) or r['job_id'] in jobs:
            raise ValueError('Duplicate/invalid job ID')
        jobs.add(r['job_id']); worker[w]+=1
    deliveries=Counter(); observed=set()
    for r in load(root/'collector-deliveries.jsonl'):
        validate(r,'log-collector','delivery_observed')
        parse_time(r['observed_timestamp']); parse_time(r['source_timestamp'])
        source_id=r.get('source_event_id')
        if source_id not in event_ids: raise ValueError('Collector refers to unknown source event')
        attempt=r.get('delivery_attempt')
        if type(attempt) is not int or attempt<1 or (source_id,attempt) in observed:
            raise ValueError('Invalid/duplicate collector delivery attempt')
        observed.add((source_id,attempt)); deliveries[source_id]+=1
    for w in WINDOW_START:
        n=sum(totals[w,r] for r in ROUTES); f=sum(failures[w,r] for r in ROUTES)
        print(f'{w}/ALL failures={f} requests={n} rate={f/n*100:.1f}%' if n else f'{w}/ALL no denominator')
        for route in ROUTES:
            t=totals[w,route]; v=failures[w,route]
            print(f'  {w}/{route} failures={v} requests={t} rate={v/t*100:.1f}%' if t else f'  {w}/{route} no denominator')
        print(f'  {w}/worker_retry_records={worker[w]}')
    print(f'collector_delivery_records={sum(deliveries.values())}')
    print(f'distinct_collector_source_events={len(deliveries)}')
    print('collector_delivery_records_excluded_from_gateway_denominator=True')
    return totals,failures,worker,deliveries

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('evidence_directory',type=Path)
    ns=args.parse_args()
    summarize(ns.evidence_directory)
