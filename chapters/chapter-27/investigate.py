#!/usr/bin/env python3
"""Read-only source-identity audit for VERIQTA simulated Case File 004.
This is not a general event-processing correctness proof or an AI root-cause tool.
"""
import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict

CONTRACT = {
 'gateway': {'order_accepted','order_status_read'},
 'order_api': {'order_written','outbox_recorded'},
 'outbox': {'relay_published'},
 'broker': {'message_delivered','delivery_acknowledged'},
 'worker': {'event_received','fulfillment_written','duplicate_suppressed'},
 'dedupe': {'dedupe_domain_contract','dedupe_policy','dedupe_inserted','dedupe_conflict'},
 'projection': {'fulfillment_lookup'},
 'context': {'release_record','alert_fired','audit_query'},
}
COMMON=('time','source','event_id','event','environment')
PER_EVENT={
 'order_accepted': ('tenant','order_id','request_id','status','route'),
 'order_status_read': ('tenant','order_id','request_id','status','fulfillment_status'),
 'order_written': ('tenant','order_id','request_id','db_outcome'),
 'outbox_recorded': ('tenant','order_id','message_id','dedupe_key'),
 'relay_published': ('tenant','order_id','message_id','dedupe_key','publish_status'),
 'message_delivered': ('tenant','order_id','message_id','delivery_id'),
 'delivery_acknowledged': ('tenant','order_id','message_id','delivery_id'),
 'event_received': ('tenant','order_id','message_id','delivery_id','dedupe_key'),
 'fulfillment_written': ('tenant','order_id','message_id','delivery_id','write_status'),
 'duplicate_suppressed': ('tenant','order_id','message_id','delivery_id','dedupe_key','prior_message_id','dedupe_scope'),
 'dedupe_domain_contract': ('semantics','required_identity_fields','contract_revision'),
 'dedupe_policy': ('key_scope','unique_fields','policy_revision'),
 'dedupe_inserted': ('tenant','order_id','message_id','dedupe_key'),
 'dedupe_conflict': ('tenant','order_id','message_id','dedupe_key','prior_message_id'),
 'fulfillment_lookup': ('tenant','order_id','query_id','result','coverage'),
 'release_record': ('component','revision','change','scope'),
 'alert_fired': ('rule','scope'),
 'audit_query': ('query','returned_count','coverage'),
}

def utc(t):
 if not isinstance(t,str) or not t.endswith('Z'): raise ValueError('timestamp must explicitly end with Z')
 v=datetime.fromisoformat(t.replace('Z','+00:00'))
 if v.tzinfo is None or v.utcoffset()!=timedelta(0): raise ValueError('timestamp not UTC')
 return v

def load(root):
 root=Path(root)
 rows=[]; seen=set()
 for file, kinds in CONTRACT.items():
  path=root/(file+'.jsonl')
  if not path.is_file(): raise ValueError(f'missing {path.name}')
  for n,line in enumerate(path.read_text().splitlines(),1):
   try:
    r=json.loads(line)
    if not isinstance(r,dict):raise ValueError('not object')
    if any(k not in r or r[k] is None or r[k]=='' for k in COMMON):raise ValueError('missing common field')
    if r['source']!=file or r['event'] not in kinds or r['environment']!='prod':raise ValueError('source/event/environment mismatch')
    if any(k not in r or r[k] is None or r[k]=='' for k in PER_EVENT[r['event']]):raise ValueError('required event field missing')
    if r['event_id'] in seen:raise ValueError('duplicate source event identity')
    seen.add(r['event_id'])
    r['_when']=utc(r['time'])
    if r['event'] in ('order_accepted','order_status_read') and (type(r['status']) is not int or not 100<=r['status']<=599): raise ValueError('invalid HTTP status')
    if r['event']=='audit_query' and (type(r['returned_count']) is not int or r['returned_count']<0):raise ValueError('invalid returned count')
    if r['event']=='dedupe_policy' and (not isinstance(r['unique_fields'],list) or not r['unique_fields'] or not all(isinstance(x,str) for x in r['unique_fields'])):raise ValueError('invalid policy key specification')
    if r['event']=='order_written' and r['db_outcome'] not in ('committed','rolled_back','unknown'):raise ValueError('invalid database transaction outcome')
    if r['event']=='relay_published' and r['publish_status'] not in ('acknowledged','failed','unknown'):raise ValueError('invalid publish outcome')
    if r['event']=='fulfillment_written' and r['write_status'] not in ('committed','failed','unknown'):raise ValueError('invalid fulfillment write outcome')
    if r['event']=='duplicate_suppressed' and r['dedupe_scope'] not in ('global','tenant'):raise ValueError('invalid suppression scope')
    if r['event'] in ('dedupe_policy','dedupe_domain_contract'):
     field='unique_fields' if r['event']=='dedupe_policy' else 'required_identity_fields'
     if not isinstance(r[field],list) or not r[field] or not all(isinstance(x,str) and x for x in r[field]):raise ValueError('invalid key-fields contract')
    if r['event']=='dedupe_policy' and r['key_scope'] not in ('global','tenant'):raise ValueError('invalid policy scope')
    if r['event']=='order_status_read' and r['fulfillment_status'] not in ('ready','pending','unknown'):raise ValueError('invalid fulfillment API status')
    if r['event']=='fulfillment_lookup' and (r['result'] not in ('present','not_found','unavailable') or r['coverage'] not in ('complete_for_key','incomplete')):raise ValueError('invalid lookup classification')
    rows.append(r)
   except (ValueError,TypeError,KeyError) as e:
    raise ValueError(f'{path.name}:{n}: {e}') from e
 return rows

def audit(root):
 rows=load(root); findings=[]
 selected=sorted([r for r in rows if r['event']=='order_accepted'],key=lambda r:r['_when'])
 def select(kind,**fields):
  matches=[r for r in rows if r['event']==kind and all(r.get(k)==v for k,v in fields.items())]
  if len(matches)>1:findings.append('AMBIGUOUS_'+kind.upper()+'_'+str(fields))
  return matches[0] if len(matches)==1 else None
 for g in selected:
  key={'tenant':g['tenant'],'order_id':g['order_id']}; label=f"{g['tenant']}/{g['order_id']}"
  api=select('order_written',**key)
  src=select('outbox_recorded',**key)
  pub=select('relay_published',**key)
  look=select('fulfillment_lookup',**key)
  read=select('order_status_read',**key)
  if not all((api,src,pub,look,read)):
   findings.append(f'{label}:INCOMPLETE_ORDER_CHAIN');continue
  if api['request_id']!=g['request_id']:findings.append(f'{label}:PUBLIC_REQUEST_ID_MISMATCH')
  if api['db_outcome']!='committed':findings.append(f'{label}:ORDER_NOT_COMMITTED_REPORTED')
  if pub['publish_status']!='acknowledged':findings.append(f'{label}:PUBLICATION_NOT_ACKNOWLEDGED_REPORTED')
  if g['status']==202 and api['db_outcome']=='rolled_back':findings.append(f'{label}:ACCEPTANCE_VS_ROLLBACK_CONFLICT')
  if not (api['_when']<=g['_when'] and src['_when']<=pub['_when']):findings.append(f'{label}:ORDER_PUBLICATION_CHRONOLOGY')
  if any(v['message_id']!=src['message_id'] for v in (pub,)) or src['dedupe_key']!=pub['dedupe_key']:
   findings.append(f'{label}:OUTBOX_PUBLICATION_IDENTITY_CONFLICT')
  ev_id=src['message_id']; deliver=select('message_delivered',message_id=ev_id); ack=select('delivery_acknowledged',message_id=ev_id)
  received=select('event_received',message_id=ev_id)
  written=select('fulfillment_written',message_id=ev_id)
  skipped=select('duplicate_suppressed',message_id=ev_id)
  added=select('dedupe_inserted',message_id=ev_id); conflict=select('dedupe_conflict',message_id=ev_id)
  if pub['publish_status']=='failed' and any(r['event']=='message_delivered' and r.get('message_id')==ev_id for r in rows):
   findings.append(f'{label}:PUBLICATION_VS_DELIVERY_CONFLICT')
  if not all((deliver,ack,received)):
   findings.append(f'{label}:BROKER_WORKER_EVIDENCE_MISSING');continue
  for o in (deliver,ack,received):
   if any(o.get(k)!=key[k] for k in key):findings.append(f'{label}:TENANT_ORDER_IDENTITY_CONFLICT')
  if not (deliver['delivery_id']==ack['delivery_id']==received['delivery_id']):findings.append(f'{label}:DELIVERY_IDENTITY_CONFLICT')
  if not (pub['_when']<=deliver['_when']<=received['_when']<=ack['_when']):findings.append(f'{label}:DELIVERY_CHRONOLOGY_CONFLICT')
  for term in (written,skipped):
   if not term:continue
   if any(term.get(k)!=key[k] for k in key) or term.get('delivery_id')!=received['delivery_id']:
    findings.append(f'{label}:WORKER_TERMINAL_IDENTITY_CONFLICT')
   if term['_when']<received['_when'] or term['_when']>ack['_when']:
    findings.append(f'{label}:WORKER_OUTCOME_CHRONOLOGY_CONFLICT')
  if (written is None)==(skipped is None):findings.append(f'{label}:WORKER_OUTCOME_MISSING_OR_CONFLICTING')
  if written:
   if written['write_status']!='committed':findings.append(f'{label}:WORKER_WRITE_NOT_COMMITTED')
   if not added:findings.append(f'{label}:DEDUP_REGISTRY_INSERT_NOT_RECORDED')
   if written['delivery_id']!=deliver['delivery_id']:findings.append(f'{label}:WORKER_DELIVERY_ID_MISMATCH')
   if look['result']=='present' and written['write_status']=='failed':findings.append(f'{label}:FAILED_WRITE_VS_PROJECTION_PRESENT')
   if look['result']=='not_found' and look['coverage']=='complete_for_key':findings.append(f'{label}:WRITE_VS_PROJECTION_CONFLICT')
   if read['fulfillment_status']=='pending' and look['result']=='present':findings.append(f'{label}:API_VS_PROJECTION_CONFLICT')
   outcome='WRITE_COMMITTED' if written['write_status']=='committed' else 'WRITE_FAILED_OR_UNVERIFIED'
  elif skipped:
   if not conflict: findings.append(f'{label}:DEDUP_CONFLICT_NOT_RECORDED')
   if skipped['delivery_id']!=deliver['delivery_id']:findings.append(f'{label}:SUPPRESSION_DELIVERY_ID_MISMATCH')
   if conflict and (skipped['prior_message_id']!=conflict['prior_message_id'] or skipped['dedupe_key']!=conflict['dedupe_key']):findings.append(f'{label}:DEDUP_CONFLICT_REFERENCE_MISMATCH')
   if conflict and (conflict['tenant']!=skipped['tenant'] or conflict['order_id']!=skipped['order_id']):findings.append(f'{label}:WORKER_REGISTRY_SUBJECT_CONFLICT')
   if skipped['dedupe_scope']=='tenant' and conflict:
    prior=next((r for r in rows if r['event']=='dedupe_inserted' and r.get('message_id')==conflict['prior_message_id']),None)
    if prior and prior['tenant']!=skipped['tenant']:findings.append(f'{label}:TENANT_SUPPRESSION_CROSS_TENANT_REFERENCE')
   if look['result']=='present':findings.append(f'{label}:SUPPRESSION_WITH_PROJECTION_PRESENT_REVIEW')
   outcome='SUPPRESSION_REPORTED'
  else:outcome='UNKNOWN'
  if read['status']!=200:findings.append(f'{label}:STATUS_QUERY_NOT_SUCCESSFUL')
  if look['coverage']!='complete_for_key':findings.append(f'{label}:PROJECTION_COVERAGE_INCOMPLETE')
  if g['status']!=202:findings.append(f'{label}:GATEWAY_ACCEPTANCE_OUTCOME_CHANGED')
  if (read['fulfillment_status']=='ready') != (look['result']=='present') and look['coverage']=='complete_for_key':findings.append(f'{label}:API_VS_LOOKUP_DISAGREEMENT')
  print(f'{label} accepted={g["status"]} published={pub["publish_status"]} ack={ack["event_id"]} worker={outcome} projection={look["result"]} api_status={read["fulfillment_status"]}')
 # Cross-tenant dedup conflicts: a repeated key across tenants is NOT automatically a duplicate message.
 inserted={r['message_id']:r for r in rows if r['event']=='dedupe_inserted'}
 for c in [r for r in rows if r['event']=='dedupe_conflict']:
  prior=inserted.get(c['prior_message_id'])
  matched=next((r for r in rows if r['event']=='duplicate_suppressed' and r.get('message_id')==c['message_id']),None)
  if matched and (matched['_when']<c['_when']):findings.append('SUPPRESSION_VS_REGISTRY_CHRONOLOGY_'+c['event_id'])
  if matched and (matched['tenant']!=c['tenant'] or matched['order_id']!=c['order_id']):findings.append('SUPPRESSION_VS_REGISTRY_SUBJECT_'+c['event_id'])
  if not prior: findings.append('DEDUP_PRIOR_EVENT_NOT_FOUND_'+c['event_id'])
  elif prior['dedupe_key']!=c['dedupe_key']:findings.append('DEDUP_PRIOR_KEY_CONFLICT_'+c['event_id'])
  elif prior['order_id']!=next((r['order_id'] for r in rows if r['event']=='order_written' and r['tenant']==prior['tenant'] and r['order_id']==prior['order_id']),None):
   findings.append('DEDUP_PRIOR_ORDER_UNVERIFIED_'+c['event_id'])
  elif prior['tenant']!=c['tenant']:
   findings.append('CROSS_TENANT_DEDUP_KEY_COLLISION_REPORTED_'+c['event_id'])
 policy=select('dedupe_policy')
 domain=select('dedupe_domain_contract')
 if policy and ((policy['key_scope']=='global' and policy['unique_fields']!=['dedupe_key']) or (policy['key_scope']=='tenant' and policy['unique_fields']!=['tenant','dedupe_key'])):
  findings.append('POLICY_SCOPE_VS_UNIQUE_FIELDS_CONFLICT')
 if domain and policy and domain['required_identity_fields'] != policy['unique_fields']:
  findings.append('DECLARED_BUSINESS_SCOPE_DIFFERS_FROM_EFFECTIVE_DEDUP_KEY')
 for c in (r for r in rows if r['event']=='dedupe_conflict'):
  prior=inserted.get(c['prior_message_id'])
  if prior and policy:
   if policy['key_scope']=='tenant' and c['tenant']!=prior['tenant']:
    findings.append('REPORTED_COLLISION_CONTRADICTS_TENANT_POLICY_'+c['event_id'])
   if c['tenant']!=prior['tenant'] and domain and domain['required_identity_fields']==['tenant','dedupe_key']:
    findings.append('CONFLICT_VS_DOMAIN_IDENTITY_'+c['event_id'])
 if policy and policy['unique_fields']==['dedupe_key']:
  print('dedupe_policy=GLOBAL_KEY_ONLY (fixture source reported; business correctness requires domain assessment)')
 print(f'raw_records={len(rows)} source_files={len(CONTRACT)}')
 if not findings: findings.append('NO_CHECKED_CONTRADICTIONS_IN_SUPPLIED_FIXTURE')
 for f in findings:print('finding='+f)
 print('fleet_wide_root_cause=NOT_ASSESSED; remediation=NOT_EXECUTED')
 return findings

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence_dir',type=Path);args=p.parse_args();audit(args.evidence_dir)
