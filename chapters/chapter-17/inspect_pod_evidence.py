#!/usr/bin/env python3
"""Evidence-led synthetic Pod probe investigation, with explicit missing-history findings."""
import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

SOURCES = {
    'pod-status.jsonl': {'status'},
    'pod-spec.jsonl': {'pod_spec'},
    'kubelet-observations.jsonl': {'probe_attempt','killing','backoff'},
    'api-events.jsonl': {'aggregated_event'},
    'application.jsonl': {'listener_started','request_completed','signal_received','shutdown_complete'},
    'context.jsonl': {'probe_attempt','oom_kill'},
}

class EvidenceError(ValueError):
    pass

def utc(value):
    if not isinstance(value, str) or not value.endswith('Z'):
        raise EvidenceError('UTC Z timestamp required')
    try:
        d = datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError as exc:
        raise EvidenceError('invalid timestamp') from exc
    if d.utcoffset().total_seconds() != 0:
        raise EvidenceError('UTC timestamp required')
    return d

def integer(v, what, *, minimum=0):
    if type(v) is not int or v < minimum:
        raise EvidenceError(f'{what} must be an integer >= {minimum}')
    return v

def fields(r, *names):
    for name in names:
        if not isinstance(r.get(name),str) or not r[name]:
            raise EvidenceError(f'missing/invalid {name} in {r.get("_origin")}')

def load(root):
    rows=[]
    for filename, kinds in SOURCES.items():
        path=root/filename
        with path.open(encoding='utf-8') as stream:
            for number,line in enumerate(stream,1):
                try: rec=json.loads(line)
                except json.JSONDecodeError as exc:
                    raise EvidenceError(f'{filename}:{number}: bad JSON') from exc
                if not isinstance(rec,dict) or rec.get('kind') not in kinds:
                    raise EvidenceError(f'{filename}:{number}: invalid source kind')
                rec['_origin']=f'{filename}:{number}'
                fields(rec,'namespace','pod','pod_uid','container')
                rec['_time']=utc(rec.get('time'))
                rows.append(rec)
    return rows

def exactly(rows,kind):
    found=[r for r in rows if r['kind']==kind]
    if len(found)!=1:
        raise EvidenceError(f'{kind}: expected exactly one, got {len(found)}')
    return found[0]

def analyze(root, uid):
    all_rows=load(root)
    selected=[r for r in all_rows if r['pod_uid']==uid]
    if not selected: raise EvidenceError('selected Pod UID not found')
    if len({(r['namespace'],r['pod'],r['container']) for r in selected})!=1:
        raise EvidenceError('contradictory selected Pod identity')
    status=exactly(selected,'status')
    spec=exactly(selected,'pod_spec')
    listener=exactly(selected,'listener_started')
    request=exactly(selected,'request_completed')
    killing=exactly(selected,'killing')
    signal=exactly(selected,'signal_received')
    shutdown=exactly(selected,'shutdown_complete')
    backoff=exactly(selected,'backoff')
    aggregated=exactly(selected,'aggregated_event')
    integer(status.get('restart_count'),'restart_count')
    integer(status.get('last_exit_code'),'last_exit_code')
    integer(listener.get('port'),'listener port',minimum=1)
    integer(spec.get('liveness_port'),'liveness port',minimum=1)
    integer(spec.get('period_seconds'),'period_seconds',minimum=1)
    integer(spec.get('failure_threshold'),'failure_threshold',minimum=1)
    integer(spec.get('timeout_seconds'),'timeout_seconds',minimum=1)
    integer(spec.get('initial_delay_seconds'),'initial_delay_seconds')
    integer(spec.get('termination_grace_seconds'),'termination_grace_seconds')
    if not 1 <= listener['port'] <= 65535 or not 1 <= spec['liveness_port'] <= 65535:
        raise EvidenceError('invalid port range')
    if type(spec.get('startup_probe_configured')) is not bool:
        raise EvidenceError('startup_probe_configured must be boolean')
    if spec['startup_probe_configured']:
        raise EvidenceError('startup probe requires additional gating evidence')
    fields(spec,'liveness_path')
    if not spec['liveness_path'].startswith('/'):
        raise EvidenceError('invalid probe path')
    integer(aggregated.get('count'),'aggregated event count',minimum=1)
    fields(aggregated,'reason','first_observed','last_observed')
    first,last=utc(aggregated['first_observed']),utc(aggregated['last_observed'])
    if first>last: raise EvidenceError('aggregated event timestamps reversed')
    cid=status.get('container_id')
    if not isinstance(cid,str) or not cid: raise EvidenceError('missing container ID')
    for r in selected:
        if r['kind'] in {'listener_started','request_completed','signal_received','shutdown_complete','probe_attempt','killing','backoff'}:
            if r.get('container_id')!=cid:
                raise EvidenceError(f'container identity mismatch in {r["_origin"]}')
    probes=sorted((r for r in selected if r['kind']=='probe_attempt'),key=lambda x:x['_time'])
    if len(probes)!=spec['failure_threshold']:
        raise EvidenceError('probe count does not support failure threshold')
    ports=[]
    for ix,r in enumerate(probes,1):
        if r.get('probe')!='liveness' or r.get('result')!='connection_refused':
            raise EvidenceError('unexpected probe kind/result')
        if r.get('sequence')!=ix:
            raise EvidenceError('nonconsecutive probe sequence')
        fields(r,'endpoint')
        uri=urlsplit(r['endpoint'])
        try: port=uri.port
        except ValueError as exc: raise EvidenceError('invalid probe port') from exc
        if uri.scheme!='http' or uri.hostname is None or port is None or uri.path!=spec['liveness_path']:
            raise EvidenceError('invalid probe endpoint')
        if port != spec['liveness_port']:
            raise EvidenceError('probe URI differs from effective Pod spec')
        ports.append(port)
    if aggregated['count']!=len(probes) or first!=probes[0]['_time'] or last!=probes[-1]['_time']:
        raise EvidenceError('aggregated Event contradicts kubelet observations')
    if status.get('waiting_reason')!='CrashLoopBackOff' or status.get('last_exit_code')!=143:
        raise EvidenceError('unexpected status/termination data')
    if signal.get('signal')!='SIGTERM' or killing.get('reason')!='failed_liveness_probe':
        raise EvidenceError('unsupported signal or killing reason')
    prior=utc(status.get('previous_started_at'))
    finished=utc(status.get('last_finished_at'))
    timeline=[prior,listener['_time'],request['_time'],* [x['_time'] for x in probes],killing['_time'],signal['_time'],shutdown['_time'],finished,backoff['_time'],status['_time']]
    if timeline!=sorted(timeline) or len(timeline)!=len(set(timeline)):
        raise EvidenceError('inconsistent execution/observation order')
    if spec['_time']>listener['_time']:
        raise EvidenceError('effective spec collected too late for modeled observation')
    print(f'raw_records={len(all_rows)} selected_pod_records={len(selected)}')
    print(f'pod_uid={uid} restart_count={status["restart_count"]} waiting={status["waiting_reason"]}')
    print(f'liveness_failures={len(probes)} probe_port={ports[0]} application_listener_port={listener["port"]}')
    print('kubelet_killing_event=1 application_sigterm_record=1')
    print('supported_boundary=liveness_probe_failed_then_kubelet_termination')
    print(f'historical_terminations_explained=1 reported_restart_count={status["restart_count"]}')
    print('earlier_restart_causes=NOT_RECONSTRUCTED')
    print('origin_of_probe_configuration=UNDETERMINED')
    return {'selected':len(selected),'failures':len(probes),'port':ports[0]}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('evidence_dir',type=Path)
    p.add_argument('--pod-uid',default='a1111111-2222-4333-8444-555555555555')
    args=p.parse_args()
    analyze(args.evidence_dir,args.pod_uid)
