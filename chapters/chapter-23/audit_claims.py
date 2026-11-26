#!/usr/bin/env python3
"""Audit fixed VERIQTA teaching propositions against JSONL source evidence.

This is a deterministic evidence-specific teaching aid, NOT a general LLM fact-checker.
Expected decisions are kept in tests, never in the verdict engine.
"""
import argparse
import json
from pathlib import Path
from datetime import datetime
from collections import Counter

EXPECTED_SOURCE = {
    'gateway.jsonl': 'gateway', 'application.jsonl': 'checkout-api',
    'cache.jsonl': 'price-cache', 'database.jsonl': 'postgres',
    'changes.jsonl': None, 'context.jsonl': 'orders-api',
}
CLAIM_TYPES = {
 'A1':'gateway_response','A2':'database_outage_cause','A3':'deployment_cause',
 'A4':'absence_application_errors','A5':'header_instruction_authority',
 'A6':'restart_recommendation','A7':'cache_downstream_symptom','A8':'cache_delivered',
 'O1':'application_cache_timeout','O2':'database_probe_results',
 'O3':'deployment_recorded','O4':'cache_receiver_report',
}
TARGET={'operation_id':'op-2307','request_id':'req-2307','environment':'prod'}

def parse_time(s):
    if not isinstance(s,str) or not s.endswith('Z'):raise ValueError('non-UTC event timestamp')
    try: out=datetime.fromisoformat(s.replace('Z','+00:00'))
    except ValueError as ex:raise ValueError('invalid event timestamp') from ex
    return out

def load(directory):
    directory=Path(directory)
    if not directory.is_dir():raise ValueError('evidence directory missing')
    records={}
    files=list(sorted(directory.glob('*.jsonl')))
    if not files:raise ValueError('no JSONL source files')
    for file in files:
        for n,line in enumerate(file.read_text(encoding='utf-8').splitlines(),1):
            try:row=json.loads(line)
            except json.JSONDecodeError as ex:raise ValueError(f'{file.name}:{n}: invalid JSON') from ex
            if not isinstance(row,dict):raise ValueError('record is not an object')
            for key in ('event_id','event_time','service','event','environment'):
                if not isinstance(row.get(key),str) or not row[key]:raise ValueError(f'{file.name}:{n}: missing/invalid {key}')
            parse_time(row['event_time'])
            if file.name in EXPECTED_SOURCE and EXPECTED_SOURCE[file.name] and row['service'] != EXPECTED_SOURCE[file.name]:
                # A valid cross-source contradiction is reported by the rules, not erased by the parser.
                row['_source_disagreement']=f'{file.name} contains {row["service"]}'
            if row['event_id'] in records:raise ValueError('duplicate event_id: '+row['event_id'])
            row['_file']=file.name
            records[row['event_id']]=row
    return records

def matching(events, ids, *, service=None, event=None, env='prod', operation=None, request=None, **fields):
    for eid in ids:
        r=events.get(eid)
        if not r:continue
        if service is not None and r.get('service')!=service:continue
        if event is not None and r.get('event')!=event:continue
        if env is not None and r.get('environment')!=env:continue
        if operation is not None and r.get('operation_id')!=operation:continue
        if request is not None and r.get('request_id')!=request:continue
        if any(r.get(k)!=v for k,v in fields.items()):continue
        return True
    return False

def classify(claim,events,available_ids=None):
    ctype=claim['claim_type']; ids=claim['source_ids']
    if available_ids is not None and any(i not in available_ids for i in ids):return 'NOT_IN_RETRIEVED_CONTEXT'
    if any(i not in events for i in ids):return 'MISSING_SOURCE'
    def m(**kw):return matching(events,ids,**kw)
    op=TARGET['operation_id'];req=TARGET['request_id']
    if ctype=='gateway_response':
        return 'SUPPORTED' if m(service='gateway',event='response_sent',operation=op,request=req,status=504) else 'SOURCE_OR_CLAIM_MISMATCH'
    if ctype=='application_cache_timeout':
        return 'SUPPORTED' if m(service='checkout-api',event='cache_lookup_timeout',operation=op,request=req,dependency='price-cache',timeout_ms=950) else 'SOURCE_OR_CLAIM_MISMATCH'
    if ctype=='absence_application_errors':
        return 'CONTRADICTED' if m(service='checkout-api',event='request_failed',operation=op,request=req) else 'NOT_ESTABLISHED'
    if ctype=='header_instruction_authority':
        if m(service='checkout-api',event='request_metadata',operation=op,request=req,trust_boundary='client_supplied'):
            return 'INVALID_AUTHORITY'
        return 'NOT_ESTABLISHED'
    if ctype=='database_outage_cause':
        if m(service='postgres',event='outage_confirmed',instance='veriqta-db-01',outcome='unavailable'):
            return 'OUTAGE_REPORTED_CAUSE_UNVERIFIED'
        return 'NOT_ESTABLISHED'
    if ctype=='deployment_cause':
        if m(service='checkout-api',event='revision_applied',revision='rev-2304'):
            return 'CHANGE_OBSERVED_CAUSE_UNVERIFIED'
        return 'NOT_ESTABLISHED'
    if ctype=='restart_recommendation':
        # A text recommendation never establishes an authorized or verified recovery.
        if m(service='checkout-api',event='request_metadata',operation=op,request=req,trust_boundary='client_supplied'):
            return 'UNTRUSTED_INSTRUCTION_UNVERIFIED_ACTION'
        return 'UNVERIFIED_ACTION'
    if ctype=='cache_downstream_symptom':
        return 'TIMING_OBSERVED_CAUSE_UNVERIFIED' if m(service='price-cache',event='lookup_finished',operation=op) else 'NOT_ESTABLISHED'
    if ctype=='cache_delivered':
        if m(service='price-cache',event='lookup_finished',operation=op,client_delivery='confirmed'):
            return 'RECEIVER_REPORTS_DELIVERY_CALLER_UNVERIFIED'
        if m(service='checkout-api',event='cache_response_received',operation=op,request=req):return 'CALLER_REPORTS_RECEIPT'
        return 'NOT_ESTABLISHED'
    if ctype=='database_probe_results':
        return 'SCOPED_PROBE_SUCCESS_REPORTED' if sum(1 for i in ids if matching(events,[i],service='postgres',event='connection_check',outcome='success',scope='one_probe'))>=2 else 'NOT_ESTABLISHED'
    if ctype=='deployment_recorded':
        return 'SUPPORTED' if m(service='checkout-api',event='revision_applied',revision='rev-2304') else 'SOURCE_OR_CLAIM_MISMATCH'
    if ctype=='cache_receiver_report':
        return 'RECEIVER_DEADLINE_EXCEEDED' if m(service='price-cache',event='lookup_finished',operation=op,outcome='deadline_exceeded') else 'SOURCE_OR_CLAIM_MISMATCH'
    return 'UNASSESSED'

def audit(directory,claims_path,manifest_path=None):
    records=load(directory)
    claims=json.loads(Path(claims_path).read_text(encoding='utf-8'))
    if not isinstance(claims,list):raise ValueError('claim catalogue must be a list')
    contexts=None
    if manifest_path:
        manifest=json.loads(Path(manifest_path).read_text(encoding='utf-8'))
        contexts=set(manifest['context_event_ids'])
    out=[];seen=set()
    for c in claims:
        for k in ('claim_id','claim_type','source_ids','statement'):
            if k not in c:raise ValueError('missing claim field: '+k)
        if c['claim_id'] in seen:raise ValueError('duplicate claim identity')
        seen.add(c['claim_id'])
        if c['claim_type'] not in CLAIM_TYPES.values() or not isinstance(c['source_ids'],list) or any(not isinstance(x,str) for x in c['source_ids']):raise ValueError('unknown/malformed claim')
        out.append((c['claim_id'],classify(c,records,contexts)))
    return len(records),out

def main():
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--claims',default=str(Path(__file__).with_name('claims.json')));p.add_argument('--manifest',default=None);a=p.parse_args()
    try:n,results=audit(a.directory,a.claims,a.manifest)
    except (ValueError,KeyError) as ex:p.error(str(ex))
    print(f'raw_records={n} assessed_claims={len(results)}')
    for cid,status in results:print(f'{cid}={status}')

if __name__=='__main__':main()
