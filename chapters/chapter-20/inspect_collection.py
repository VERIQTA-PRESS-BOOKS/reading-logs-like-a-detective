#!/usr/bin/env python3
"""Evaluate source-aware distributed-log queries; derive results from input data."""
import argparse
import json
from datetime import datetime
from pathlib import Path

SOURCES = {'gateway.jsonl':'gateway', 'orders.jsonl':'orders-api',
           'inventory.jsonl':'inventory-service','collector.jsonl':'log-collector'}
COLLECTION_FIELDS={'ingest_time','observed_time','collection_path'}

def utc(text):
    if not isinstance(text,str) or not text.endswith('Z'):
        raise ValueError('UTC-Z timestamp expected')
    try: parsed=datetime.fromisoformat(text.replace('Z','+00:00'))
    except ValueError as exc: raise ValueError('malformed timestamp') from exc
    if parsed.utcoffset().total_seconds()!=0: raise ValueError('non-UTC time')
    return parsed

def load(directory):
    rows=[]
    for filename,svc in SOURCES.items():
        for n,line in enumerate((Path(directory)/filename).read_text(encoding='utf8').splitlines(),1):
            try: data=json.loads(line)
            except json.JSONDecodeError as exc: raise ValueError(f'{filename}:{n}: invalid JSON') from exc
            if not isinstance(data,dict) or data.get('service')!=svc:
                raise ValueError(f'{filename}:{n}: source mismatch')
            for fld in ('event_id','event','environment','source_instance','source_lifetime'):
                if not isinstance(data.get(fld),str) or not data[fld]:
                    raise ValueError(f'{filename}:{n}: {fld} invalid')
            for fld in ('event_time','ingest_time'):
                data['_'+fld]=utc(data.get(fld))
            if data['_ingest_time']<data['_event_time']:
                raise ValueError(f'{filename}:{n}: timestamp inversion; clock uncertainty')
            if 'observed_time' in data:
                observed=utc(data['observed_time'])
                if not data['_event_time']<=observed<=data['_ingest_time']:
                    raise ValueError(f'{filename}:{n}: observation chronology')
            data['_origin']=f'{filename}:{n}'
            rows.append(data)
    return rows

def key(row):
    return (row['service'],row['source_instance'],row['source_lifetime'],row['event_id'])

def semantic(row):
    return {field:value for field,value in row.items() if not field.startswith('_') and field not in COLLECTION_FIELDS}

def dedup(rows):
    unique={}; dup=[]
    for r in rows:
        identity=key(r)
        if identity in unique:
            if semantic(r)!=semantic(unique[identity]):
                raise ValueError('source event identity has contradictory content')
            dup.append(r)
            if r['_ingest_time']<unique[identity]['_ingest_time']:
                unique[identity]=r
        else: unique[identity]=r
    return list(unique.values()),dup

def search(rows, *, operation=None, environment=None, service=None,
           event_start=None, event_end=None, ingest_start=None, ingest_end=None, limit=None):
    """Half-open UTC windows; expose full candidate count and truncation."""
    if limit is not None and (type(limit) is not int or limit<1): raise ValueError('positive limit required')
    matches=[]
    for r in rows:
        if operation is not None and r.get('operation_id')!=operation:continue
        if environment is not None and r['environment']!=environment:continue
        if service is not None and r['service']!=service:continue
        if event_start is not None and r['_event_time']<utc(event_start):continue
        if event_end is not None and r['_event_time']>=utc(event_end):continue
        if ingest_start is not None and r['_ingest_time']<utc(ingest_start):continue
        if ingest_end is not None and r['_ingest_time']>=utc(ingest_end):continue
        matches.append(r)
    matches.sort(key=lambda r:(r['_event_time'],key(r),r['_ingest_time']))
    total=len(matches)
    returned=matches if limit is None else matches[:limit]
    return {'rows':returned,'matched':total,'returned':len(returned),
            'truncated':len(returned)<total,'complete_within_loaded_files':len(returned)==total}

def gaps(rows):
    streams={}
    for r in rows:
        if r['service']!='inventory-service' or 'sequence' not in r: continue
        seq=r['sequence']
        if type(seq) is not int or seq<0:raise ValueError('invalid source sequence')
        identity=(r['source_instance'],r['source_lifetime'],r.get('stream'))
        if not identity[2]:raise ValueError('missing stream identity')
        streams.setdefault(identity,set()).add(seq)
    missing={}
    for ident,seqs in streams.items():
        expected=set(range(min(seqs),max(seqs)+1))
        if expected-seqs:missing[ident]=sorted(expected-seqs)
    reports=[r for r in rows if r.get('event')=='sequence_gap_observed']
    for report in reports:
        expected=report.get('expected_sequence');received=report.get('received_sequence')
        if type(expected) is not int or type(received) is not int or expected>=received:
            raise ValueError('invalid collector gap report')
        if not any(report.get('stream')==ident[2] and expected in seqs for ident,seqs in missing.items()):
            raise ValueError('collector gap uncorroborated by retained stream discontinuity')
    return missing

def analyze(directory,*,operation='op-2007',environment='prod',
            event_start='2026-10-14T09:15:00Z',event_end='2026-10-14T09:16:00Z',
            early_ingest_end='2026-10-14T09:16:00Z',late_ingest_end='2026-10-14T09:20:00Z'):
    rows=load(directory)
    selected=search(rows,operation=operation,environment=environment,event_start=event_start,event_end=event_end,
                    ingest_end=late_ingest_end)['rows']
    unique,duplicate=dedup(selected)
    early=search(unique,ingest_end=early_ingest_end)['rows']
    late=search(unique,ingest_start=early_ingest_end,ingest_end=late_ingest_end)['rows']
    gap_map=gaps(rows)
    gateway=[r for r in unique if r['service']=='gateway' and r['event']=='response_sent']
    orders_timeout=any(r['service']=='orders-api' and r['event']=='inventory_call_timeout' for r in unique)
    inventory_reject=any(r['service']=='inventory-service' and r['event']=='admission_rejected' for r in unique)
    print(f'raw_records={len(rows)} selected_raw={len(selected)} unique_selected={len(unique)}')
    print(f'collection_retry_copies={len(duplicate)}')
    print(f'early_ingested_unique={len(early)} late_ingested_unique={len(late)}')
    print('source_sequence_gaps='+','.join(f'{ident[2]}:{v}' for ident,v in gap_map.items()))
    print('missing_record_content=UNKNOWN')
    print('gateway_responses='+','.join(str(r.get('status')) for r in gateway))
    print('orders_timeout='+str(orders_timeout)+' inventory_rejection='+str(inventory_reject))
    print('root_origin_of_capacity_policy=UNDETERMINED')
    return dict(raw=len(rows),selected=len(selected),unique=len(unique),early=len(early),late=len(late),dups=len(duplicate),gaps=gap_map)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence_dir',type=Path)
    p.add_argument('--operation',default='op-2007');p.add_argument('--environment',default='prod')
    p.add_argument('--event-start',default='2026-10-14T09:15:00Z');p.add_argument('--event-end',default='2026-10-14T09:16:00Z')
    p.add_argument('--early-ingest-end',default='2026-10-14T09:16:00Z');p.add_argument('--late-ingest-end',default='2026-10-14T09:20:00Z')
    x=p.parse_args();analyze(x.evidence_dir,operation=x.operation,environment=x.environment,event_start=x.event_start,event_end=x.event_end,early_ingest_end=x.early_ingest_end,late_ingest_end=x.late_ingest_end)
