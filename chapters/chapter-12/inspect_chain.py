#!/usr/bin/env python3
"""Inspect scoped synthetic log relationships; do not assert a root cause."""
import argparse
import json
from datetime import datetime
from pathlib import Path

FILES=('gateway.jsonl','orders-api.jsonl','inventory-service.jsonl','notification-worker.jsonl')

def parse_time(value):
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError('timezone-aware timestamp required')
    return dt

def read(root):
    records=[]
    for name in FILES:
        with (root/name).open(encoding='utf-8') as handle:
            for number, line in enumerate(handle,1):
                try: row=json.loads(line)
                except json.JSONDecodeError as error: raise ValueError(f'{name}:{number}: invalid JSON: {error.msg}') from error
                if not isinstance(row,dict) or not all(k in row for k in ('timestamp','service','environment','level','event')):
                    raise ValueError(f'{name}:{number}: missing required fields')
                try: parse_time(row['timestamp'])
                except (TypeError,ValueError) as error: raise ValueError(f'{name}:{number}: invalid timestamp') from error
                records.append((name,number,row))
    return records

def analyze(root, request_id, environment='prod'):
    records=read(root)
    scope=[item for item in records if item[2]['environment']==environment]
    primary=[item for item in scope if item[2].get('request_id')==request_id]
    if not primary:raise ValueError('Request not found within requested environment')
    ops={item[2]['operation_id'] for item in primary if item[2].get('operation_id')}
    # Reject another parent request claiming any operation in this same environment.
    conflicts=[item for item in scope if item[2].get('operation_id') in ops and item[2].get('request_id') not in (None,request_id)]
    if conflicts:raise ValueError('Ambiguous operation parent request')
    linked=[item for item in scope if item[2].get('operation_id') in ops]
    matches={(name,num):(name,num,row) for name,num,row in primary+linked}
    result=sorted(matches.values(),key=lambda x:(parse_time(x[2]['timestamp']),x[0],x[1]))
    errors=sorted((x for x in scope if x[2]['level']=='ERROR'),key=lambda x:parse_time(x[2]['timestamp']))
    print(f'source_records={len(records)}')
    print(f'global_error_records_in_scope={len(errors)}')
    print(f'direct_request_records={len(primary)}')
    print(f'linked_operation_matches={len(linked)}')
    print(f'unique_journey_records={len(result)}')
    print(f'relevant_error_records={sum(x[2]["level"]=="ERROR" for x in result)}')
    print('earliest_recorded_error_by_timestamp='+ (errors[0][2]['event'] if errors else 'NONE'))
    print('recorded_timestamp_order_is_verified=False')
    for name,num,row in result:
        print(f'{name}:{num} {row["timestamp"]} {row["service"]} {row["level"]} {row["event"]}')
    print('underlying_failure_cause=UNDETERMINED')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('evidence_directory',type=Path)
    parser.add_argument('--request-id',default='req-1212')
    parser.add_argument('--environment',default='prod')
    args=parser.parse_args()
    analyze(args.evidence_directory,args.request_id,args.environment)
