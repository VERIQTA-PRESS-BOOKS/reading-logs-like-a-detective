#!/usr/bin/env python3
"""Analyze synthetic systemd-like logs. Source provenance and policy are explicit."""
import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

UNIT='veriqta-orders-api.service'

def parse_time(value):
    if not isinstance(value,str): raise ValueError('timestamp is not a string')
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if dt.utcoffset() is None: raise ValueError('timestamp lacks timezone')
    return dt

def load(path):
    rows=[]
    with path.open(encoding='utf8') as stream:
        for number,line in enumerate(stream,1):
            try: row=json.loads(line)
            except json.JSONDecodeError as ex: raise ValueError(f'{path.name}:{number}: invalid JSON: {ex.msg}') from ex
            if not isinstance(row,dict): raise ValueError(f'{path.name}:{number}: expected object')
            for field in ('timestamp','_BOOT_ID','unit','environment','origin','event'):
                if field not in row: raise ValueError(f'{path.name}:{number}: missing {field}')
            try: row['_time_sort']=parse_time(row['timestamp'])
            except (ValueError,TypeError) as ex: raise ValueError(f'{path.name}:{number}: {ex}') from ex
            row['_file']=path.name;row['_line']=number
            rows.append(row)
    return rows

def analyze(root,unit=UNIT,environment='prod'):
    rows=load(root/'startup.jsonl')+load(root/'context.jsonl')
    selected=sorted((r for r in rows if r['unit']==unit and r['environment']==environment),key=lambda x:x['_time_sort'])
    if not selected: raise ValueError('No records in selected scope')
    if len({r['_BOOT_ID'] for r in selected})!=1: raise ValueError('Multiple boots in selected scope')
    starts={}; exits={}; app_by_pid=defaultdict(list); forbidden=[]
    for r in selected:
        evt=r['event'];origin=r['origin'];pid=r.get('pid')
        if origin=='manager':
            if '_SYSTEMD_INVOCATION_ID' in r: raise ValueError('Manager record falsely has service invocation metadata')
            if evt=='process_started':
                if pid in starts: raise ValueError('Duplicate PID start')
                starts[pid]=r
            if evt=='main_process_exited':
                if pid in exits: raise ValueError('Duplicate PID exit')
                exits[pid]=r
        elif origin=='application':
            if '_SYSTEMD_INVOCATION_ID' not in r or '_PID' not in r:
                raise ValueError('Application journal identity missing')
            app_by_pid[int(r['_PID'])].append(r)
        else: raise ValueError('Unknown source origin')
    for pid,exit_row in exits.items():
        if pid not in starts: raise ValueError('Exit has no preceding process start')
        if exit_row['_time_sort'] < starts[pid]['_time_sort']:
            raise ValueError('Exit precedes process start')
    if not starts: raise ValueError('No executed process represented')
    if set(starts)!=set(exits): raise ValueError('Incomplete process lifecycle; cannot assert all attempts failed')
    for pid,application in app_by_pid.items():
        if pid not in starts: raise ValueError('Application log has no matching process start')
        if len({r['_SYSTEMD_INVOCATION_ID'] for r in application})!=1:
            raise ValueError('Contradictory invocation IDs on one PID')
        if any(r['_time_sort']<starts[pid]['_time_sort'] or r['_time_sort']>exits[pid]['_time_sort'] for r in application):
            raise ValueError('Application record outside process lifecycle')
    refusals=[r for r in selected if r['event']=='start_refused_rate_limit']
    if refusals and (len(starts)!=2 or len(refusals)!=1):
        raise ValueError('Rate limit fixture inconsistent with two-start policy')
    if refusals:
        first=min(r['_time_sort'] for r in starts.values()); last=refusals[0]['_time_sort']
        if (last-first).total_seconds() >= 30: raise ValueError('Refusal outside 30s simulated interval')
        if refusals[0].get('attempt')!=3: raise ValueError('Refused start must be third requested attempt')
        if any(r['_time_sort']>=refusals[0]['_time_sort'] for r in starts.values()): raise ValueError('Process began after refused start')
    if len(starts)==2:
        requests=sorted((r for r in selected if r['event']=='start_requested'),key=lambda r:r['_time_sort'])
        if len(requests)!=2: raise ValueError('Expected two allowed start requests')
        first_exit_record=min(exits.values(),key=lambda r:r['_time_sort'])
        if (requests[1]['_time_sort']-first_exit_record['_time_sort']).total_seconds()<5:
            raise ValueError('Second start request violates declared 5s restart delay')
        first_exit=exits[min(exits,key=lambda p:starts[p]['_time_sort'])]
        second_start=starts[max(starts,key=lambda p:starts[p]['_time_sort'])]
        if (second_start['_time_sort']-first_exit['_time_sort']).total_seconds()<5:
            raise ValueError('Second start violates declared 5s restart delay')
    print(f'source_records={len(rows)}')
    print(f'selected_records={len(selected)}')
    print(f'executed_processes={len(starts)}')
    print(f'refused_start_requests={len(refusals)}')
    for pid in sorted(starts,key=lambda p:starts[p]['_time_sort']):
        app=app_by_pid.get(pid,[])
        print(f'pid={pid} application_events={",".join(r["event"] for r in app)} exit_status={exits[pid].get("exit_status")}')
    print('observed_startup_boundary=APPLICATION_CONFIG_VALIDATION')
    print('origin_of_invalid_config=UNDETERMINED')
    print('actual_systemd_reproduction=NOT_PERFORMED')
    return selected

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('evidence_dir',type=Path)
    ap.add_argument('--unit',default=UNIT);ap.add_argument('--environment',default='prod')
    a=ap.parse_args();analyze(a.evidence_dir,a.unit,a.environment)
