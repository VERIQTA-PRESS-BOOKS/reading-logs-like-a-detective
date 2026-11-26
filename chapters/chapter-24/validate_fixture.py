#!/usr/bin/env python3
"""Tests malformed input separately from valid and contradictory source observations."""
import json, shutil, tempfile
from pathlib import Path
from inspect_case import investigate, EvidenceError
ROOT=Path(__file__).parent/'evidence'
base=investigate(ROOT)
assert base['raw_records']==28 and len(base['operations'])==3 and not base['findings']

def mutate(filename,eid,changes):
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for src in ROOT.glob('*.jsonl'):shutil.copy(src,tmp/src.name)
        target=tmp/filename
        data=[json.loads(line) for line in target.read_text().splitlines()]
        for row in data:
            if row['event_id']==eid:
                for key,val in changes.items():
                    if val is None:row.pop(key,None)
                    else:row[key]=val
                break
        else:raise AssertionError('not found: '+eid)
        target.write_text(''.join(json.dumps(row,sort_keys=True)+'\n' for row in data))
        return investigate(tmp)

def expect_find(filename,eid,change,code):
    result=mutate(filename,eid,change)
    assert code in [finding['code'] for finding in result['findings']],(eid,code,result['findings'])

def expect_bad(filename,eid,change):
    try:mutate(filename,eid,change)
    except EvidenceError:return
    raise AssertionError('malformed evidence was accepted')

invalid=[
 ('gateway.jsonl','gw-2401',{'time':'not-a-time'}),
 ('gateway.jsonl','gw-2401',{'status':'503'}),
 ('gateway.jsonl','gw-2401',{'request_id':None}),
 ('gateway.jsonl','gw-2402',{'event_id':'gw-2401'}),
 ('identity.jsonl','id-2401',{'source':'gateway'}),
 ('inventory.jsonl','inv-2401e',{'downstream_request_id':None}),
]
for args in invalid:expect_bad(*args)

cases=[
 ('orders.jsonl','ord-2402',{'downstream_request_id':'inv-wrong'},'DOWNSTREAM_REQUEST_ID_CONFLICT'),
 ('inventory.jsonl','inv-2401e',{'downstream_request_id':'inv-other'},'DOWNSTREAM_REQUEST_ID_CONFLICT'),
 ('orders.jsonl','ord-2402',{'operation_id':'order-other'},'APPLICATION_LIFECYCLE_INCOMPLETE'),
 ('gateway.jsonl','gw-2401',{'request_id':'req-other'},'PUBLIC_REQUEST_ID_CONFLICT'),
 ('orders.jsonl','ord-2401',{'request_id':'req-other'},'PUBLIC_REQUEST_ID_CONFLICT'),
 ('identity.jsonl','id-2401',{'environment':'stage'},'CROSS_ENVIRONMENT_RECORD_EXCLUDED'),
 ('inventory.jsonl','inv-2401e',{'decision':'allow'},'AUTHORIZATION_OUTCOME_CONFLICT'),
 ('inventory.jsonl','inv-2401e',{'observed_audience':'inventory-service'},'TOKEN_AUDIENCE_DISAGREEMENT'),
 ('gateway.jsonl','gw-2401',{'status':201},'APPLICATION_GATEWAY_OUTCOME_CONFLICT'),
 ('identity.jsonl','id-2401',{'audience':'inventory-service'},'TOKEN_AUDIENCE_DISAGREEMENT'),
 ('configuration.jsonl','cfg-2402',{'value':'inventory-service'},'DECLARED_RUNTIME_BEHAVIOR_DISAGREEMENT'),
 ('inventory.jsonl','inv-2401e',{'token_id':'tok-other'},'TOKEN_IDENTITY_CONFLICT'),
 ('inventory.jsonl','inv-2401e',{'http_status':200},'AUTHORIZATION_OUTCOME_CONFLICT'),
 ('orders.jsonl','ord-2402',{'time':'2026-10-14T09:04:18.000Z'},'CHRONOLOGY_CONFLICT'),
 ('orders.jsonl','ord-2403',{'downstream_status':200},'APPLICATION_DOWNSTREAM_STATUS_CONFLICT'),
]
for args in cases:expect_find(*args)

# Alternative source observations can be valid and must remain inspectable.
modified=mutate('context.jsonl','ctx-2401',{'queue_depth':999})
assert not modified['findings'] and modified['operations']==base['operations']
# A changed case outcome is a recorded finding rather than fatal corruption.
modified=mutate('inventory.jsonl','inv-2401e',{'decision':'allow','http_status':200})
assert 'ALLOWED_DOWNSTREAM_BUT_ORDER_REJECTED' in [r['code'] for r in modified['findings']]
# No green deployment proves recovery.
assert base['recovery']=='NOT_OBSERVED'
print('baseline=PASS')
print(f'invalid_source_tests={len(invalid)}/{len(invalid)}')
print(f'valid_evidence_variations={len(cases)+2}/{len(cases)+2}')
print('source_correlations=PASS')
