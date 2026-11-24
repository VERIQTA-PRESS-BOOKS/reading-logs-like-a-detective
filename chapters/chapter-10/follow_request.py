#!/usr/bin/env python3
"""Select candidate request records with scope and ambiguity safeguards."""
import argparse
import json
import sys
from pathlib import Path

FILES = ('gateway-access.jsonl','gateway-error.jsonl','orders-api.jsonl',
         'inventory-service.jsonl','notification-worker.jsonl','postgres.jsonl')

class AmbiguousJoin(ValueError):
    pass

def load(root):
    rows=[]
    for filename in FILES:
        with (root/filename).open(encoding='utf-8') as source:
            for lineno, text in enumerate(source,1):
                try:
                    record=json.loads(text)
                except json.JSONDecodeError as exc:
                    raise ValueError(f'{filename}:{lineno}: malformed JSON: {exc.msg}') from exc
                if not isinstance(record,dict):
                    raise ValueError(f'{filename}:{lineno}: expected JSON object')
                if not record.get('environment') or not record.get('event'):
                    raise ValueError(f'{filename}:{lineno}: missing environment or event')
                record['_source']=filename
                record['_line']=lineno
                rows.append(record)
    return rows

def follow(root,edge_id,environment='prod'):
    rows=load(root)
    direct=[r for r in rows if r.get('edge_request_id')==edge_id and r['environment']==environment]
    if not direct: raise ValueError('No request records found within selected environment')
    gateway=[r for r in direct if r['_source']=='gateway-access.jsonl']
    if not gateway: raise ValueError('No gateway access record for selected request')
    known_conn={r.get('connection_number') for r in gateway if r.get('connection_number') is not None}
    known_routes={r.get('route') for r in gateway if r.get('route')}
    verified=[]
    for r in direct:
        if r['_source']=='gateway-error.jsonl':
            if (r.get('connection_number') not in known_conn or
                r.get('route') not in known_routes or
                r.get('edge_request_id_provenance') != 'synthetic_enrichment_from_connection_and_route'):
                raise AmbiguousJoin('Unverified gateway error enrichment; inspect original error and access context')
        verified.append(r)
    ops={r['operation_id'] for r in verified if r['_source']=='orders-api.jsonl' and r.get('operation_id')}
    cross_scope=[r for r in rows if r.get('operation_id') in ops and r['environment']!=environment]
    linked=[r for r in rows if r.get('operation_id') in ops and r['environment']==environment]
    conflicting=[r for r in linked if r.get('edge_request_id') not in (None,edge_id)]
    if conflicting: raise AmbiguousJoin('Operation ID maps to different request in selected environment')
    combined={(r['_source'],r['_line']):r for r in verified+linked}
    output=sorted(combined.values(),key=lambda r:(r['timestamp'],r['_source'],r['_line']))
    print(f'jsonl_source_records={len(rows)}')
    print(f'direct_request_matches={len(verified)}')
    print(f'operation_keys={len(ops)}')
    print(f'cross_environment_operation_collisions={len(cross_scope)}')
    print(f'unique_journey_records={len(output)}')
    for r in output:
        print(f"{r['timestamp']} {r['service']} {r['event']} {r['_source']}:{r['_line']}")
    return output

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('evidence_dir',type=Path)
    parser.add_argument('--edge-id',default='edge-1047')
    parser.add_argument('--environment',default='prod')
    args=parser.parse_args()
    try:
        follow(args.evidence_dir,args.edge_id,args.environment)
    except (AmbiguousJoin, ValueError, OSError) as exc:
        print(f'INVESTIGATION_INCOMPLETE: {exc}',file=sys.stderr)
        raise SystemExit(2)
