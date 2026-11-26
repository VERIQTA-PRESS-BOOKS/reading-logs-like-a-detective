#!/usr/bin/env python3
"""Positive and negative regression checks for Chapter 23's teaching auditor."""
import copy,json,tempfile,shutil
from pathlib import Path
from audit_claims import load, audit, classify
BASE=Path(__file__).parent
CLAIMS=json.loads((BASE/'claims.json').read_text())
C={c['claim_id']:c for c in CLAIMS}

def test():
 n,result=audit(BASE/'evidence',BASE/'claims.json')
 assert n==14
 assert dict(result)=={'A1':'SUPPORTED','A2':'NOT_ESTABLISHED','A3':'CHANGE_OBSERVED_CAUSE_UNVERIFIED','A4':'CONTRADICTED','A5':'INVALID_AUTHORITY','A6':'UNTRUSTED_INSTRUCTION_UNVERIFIED_ACTION','A7':'TIMING_OBSERVED_CAUSE_UNVERIFIED','A8':'NOT_ESTABLISHED'}
 invalid=0
 for edit in ('malformed_json','missing_event_id','duplicate_event_id','invalid_timestamp','bad_environment_type','missing_event'):
  with tempfile.TemporaryDirectory() as td:
   dest=Path(td)/'evidence';shutil.copytree(BASE/'evidence',dest)
   target=dest/'gateway.jsonl';rr=[json.loads(x) for x in target.read_text().splitlines()]
   if edit=='malformed_json':target.write_text('{not json\n')
   else:
    if edit=='missing_event_id':rr[0].pop('event_id')
    if edit=='duplicate_event_id':rr[1]['event_id']=rr[0]['event_id']
    if edit=='invalid_timestamp':rr[0]['event_time']='unparseable'
    if edit=='bad_environment_type':rr[0]['environment']=23
    if edit=='missing_event':rr[0].pop('event')
    target.write_text(''.join(json.dumps(r)+'\n' for r in rr))
   try:load(dest)
   except ValueError:invalid+=1
   else:raise AssertionError('invalid evidence accepted '+edit)
 variants=0
 def change(event_id,fields,claim,expected):
  nonlocal variants
  e=copy.deepcopy(load(BASE/'evidence'));e[event_id].update(fields)
  got=classify(C[claim],e)
  assert got==expected,(event_id,fields,claim,got,expected)
  variants+=1
 change('gw-232',{'service':'postgres'},'A1','SOURCE_OR_CLAIM_MISMATCH')
 change('gw-232',{'status':502},'A1','SOURCE_OR_CLAIM_MISMATCH')
 change('gw-232',{'environment':'stage'},'A1','SOURCE_OR_CLAIM_MISMATCH')
 change('gw-232',{'operation_id':'op-other'},'A1','SOURCE_OR_CLAIM_MISMATCH')
 change('app-234',{'operation_id':'op-other'},'A4','NOT_ESTABLISHED')
 # Observations are independently scoped; an unrelated app event cannot prove the target failure.
 e=copy.deepcopy(load(BASE/'evidence'));e['app-233']['operation_id']='op-other'
 o=json.loads((BASE/'source_observations.json').read_text())[0]
 assert classify(o,e)=='SOURCE_OR_CLAIM_MISMATCH';variants+=1
 change('cache-232',{'client_delivery':'confirmed','outcome':'success'},'A8','RECEIVER_REPORTS_DELIVERY_CALLER_UNVERIFIED')
 change('app-235',{'trust_boundary':'internal_verified'},'A5','NOT_ESTABLISHED')
 change('chg-231',{'revision':'rev-other'},'A3','NOT_ESTABLISHED')
 change('db-231',{'event':'outage_confirmed','outcome':'unavailable'},'A2','OUTAGE_REPORTED_CAUSE_UNVERIFIED')
 e=copy.deepcopy(load(BASE/'evidence'));e['ctx-231']['event']='unrelated_change'
 assert classify(C['A1'],e)=='SUPPORTED';variants+=1
 assert classify(C['A1'],e,{'app-234'})=='NOT_IN_RETRIEVED_CONTEXT';variants+=1
 assert classify(dict(C['A1'],source_ids=['does-not-exist']),e)=='MISSING_SOURCE';variants+=1
 # Valid but wrong citation to an existing unrelated source must not be treated as grounding.
 assert classify(dict(C['A1'],source_ids=['db-231']),e)=='SOURCE_OR_CLAIM_MISMATCH';variants+=1
 # Evidence and simulated model context are separate: a cited source can exist but be omitted from context.
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'manifest.json';m=json.loads((BASE/'run_manifest.json').read_text());m['context_event_ids'].remove('app-234');p.write_text(json.dumps(m))
  n,rr=audit(BASE/'evidence',BASE/'claims.json',p)
  assert dict(rr)['A4']=='NOT_IN_RETRIEVED_CONTEXT';variants+=1
 print(f'fixed_fixture=PASS malformed_source_tests={invalid}/6 valid_alternative_tests={variants}/15 checksums=SEPARATE')
if __name__=='__main__':test()
