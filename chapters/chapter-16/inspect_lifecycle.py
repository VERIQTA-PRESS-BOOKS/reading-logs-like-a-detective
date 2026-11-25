#!/usr/bin/env python3
"""Derive execution boundaries from synthetic Docker-like events and log timestamps."""
import argparse
import json
from datetime import datetime
from pathlib import Path

SOURCES = ('runtime.jsonl', 'application.jsonl', 'context.jsonl')

def when(value, source):
    if not isinstance(value, str):
        raise ValueError(f'{source}: timestamp must be text')
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if dt.utcoffset() is None:
            raise ValueError('timezone required')
        return dt
    except (ValueError, TypeError) as e:
        raise ValueError(f'{source}: invalid timestamp: {e}') from e

def load(root):
    result = []
    for name in SOURCES:
        with (root/name).open(encoding='utf-8') as stream:
            for line, raw in enumerate(stream, 1):
                source=f'{name}:{line}'
                try:
                    record=json.loads(raw)
                except json.JSONDecodeError as e:
                    raise ValueError(f'{source}: invalid JSON: {e.msg}') from e
                if not isinstance(record, dict):
                    raise ValueError(f'{source}: expected object')
                moment=when(record.get('time'), source)
                if name=='runtime.jsonl':
                    if record.get('Type')!='container' or record.get('Action') not in ('start','die'):
                        raise ValueError(f'{source}: unsupported runtime event')
                    actor=record.get('Actor')
                    if not isinstance(actor,dict) or not isinstance(actor.get('ID'),str) or not isinstance(actor.get('Attributes'),dict):
                        raise ValueError(f'{source}: malformed Actor')
                    scope=record.get('scope')
                    if not isinstance(scope,dict) or not all(isinstance(scope.get(k),str) for k in ('boot','environment')):
                        raise ValueError(f'{source}: malformed scope')
                    attrs=actor['Attributes']
                    if record['Action']=='start':
                        if not str(attrs.get('pid','')).isdigit():
                            raise ValueError(f'{source}: start requires positive pid')
                    else:
                        if not str(attrs.get('exitCode','')).isdigit() or attrs.get('oomKilled') not in ('true','false'):
                            raise ValueError(f'{source}: die requires exitCode/oomKilled')
                elif name=='application.jsonl':
                    if record.get('event') not in ('config_loaded','config_rejected'):
                        raise ValueError(f'{source}: unsupported application event')
                    for field in ('container_id','boot','environment','stream','revision'):
                        if not isinstance(record.get(field),str) or not record[field]:
                            raise ValueError(f'{source}: missing {field}')
                    if record['stream'] not in ('stdout','stderr'):
                        raise ValueError(f'{source}: unsupported stream')
                    if record['event']=='config_rejected' and not all(isinstance(record.get(k),str) and record[k] for k in ('key','value','expected')):
                        raise ValueError(f'{source}: invalid config failure')
                result.append((name, line, record, moment))
    return result

def analyze(root, cid='a16f0d3b77c2', boot='boot-vq-16', env='lab'):
    rows=load(root)
    runtime=[r for r in rows if r[0]=='runtime.jsonl' and r[2]['Actor']['ID']==cid and r[2]['scope']=={'boot':boot,'environment':env}]
    application=[r for r in rows if r[0]=='application.jsonl' and r[2]['container_id']==cid and r[2]['boot']==boot and r[2]['environment']==env]
    if not runtime:
        raise ValueError('no runtime evidence for selected identity')
    # Source order is not trusted; use the recorded-time order in this fixed single-host fixture.
    runtime.sort(key=lambda r:r[3])
    attempts=[]
    current=None
    for r in runtime:
        action=r[2]['Action']
        if action=='start':
            if current is not None:
                raise ValueError(f'{r[0]}:{r[1]}: new start before previous die')
            current={'start':r,'die':None,'app':[]}
        elif action=='die':
            if current is None:
                raise ValueError(f'{r[0]}:{r[1]}: die without start')
            if r[3]<=current['start'][3]:
                raise ValueError(f'{r[0]}:{r[1]}: death not after start')
            current['die']=r
            attempts.append(current)
            current=None
    if current:
        raise ValueError('incomplete final execution; cannot assert complete attempt')
    # Each observed application log must map to exactly one bounded execution.
    for r in application:
        matches=[a for a in attempts if a['start'][3] <=r[3]<=a['die'][3]]
        if len(matches)!=1:
            raise ValueError(f'{r[0]}:{r[1]}: missing or ambiguous execution association')
        matches[0]['app'].append(r)
    if any(a['start'][3]>=a['die'][3] for a in attempts):
        raise ValueError('overlapping or inverted lifecycle')
    if any(attempts[i]['die'][3]>=attempts[i+1]['start'][3] for i in range(len(attempts)-1)):
        raise ValueError('overlapping executions')
    # The documented 10-second startup condition is verified only for the FIRST attempt.
    if (attempts[0]['die'][3]-attempts[0]['start'][3]).total_seconds()<10:
        raise ValueError('initial execution below documented 10-second monitoring threshold')
    print(f'raw_records={len(rows)} selected_records={len(runtime)+len(application)} complete_attempts={len(attempts)}')
    for index,a in enumerate(attempts,1):
        attrs=a['die'][2]['Actor']['Attributes']
        failures=[r for r in a['app'] if r[2]['event']=='config_rejected']
        print(f'run-{index:02d}: exit_code={attrs["exitCode"]} oom_killed={attrs["oomKilled"]} config_rejections={len(failures)}')
    print('attempt_association=DERIVED_FROM_CONTAINER_SCOPE_AND_TIMESTAMP_INTERVALS')
    print('restart_initiator=NOT_INFERABLE_FROM_START_DIE_ALONE')
    print('origin_of_invalid_config=UNDETERMINED')
    return attempts

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('evidence_dir',type=Path)
    args=p.parse_args()
    analyze(args.evidence_dir)
