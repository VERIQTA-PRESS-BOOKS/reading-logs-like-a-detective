#!/usr/bin/env python3
"""Mutation-based schema and evidence-consistency tests for simulated Case File 004."""
import json, tempfile, shutil
from pathlib import Path
from investigate import audit
from contextlib import redirect_stdout
from io import StringIO

ROOT=Path(__file__).parent/'evidence'

def run(path):
 out=StringIO()
 with redirect_stdout(out): audit(path)
 return out.getvalue()

def mutation(file,event_id,key,value,invalid=False,expect=None):
 with tempfile.TemporaryDirectory() as temp:
  dst=Path(temp);shutil.copytree(ROOT,dst/'evidence'); dest=dst/'evidence'/file
  records=[json.loads(s) for s in dest.read_text().splitlines()]
  matches=[r for r in records if r['event_id']==event_id]
  assert len(matches)==1,(file,event_id)
  matches[0][key]=value
  dest.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in records))
  try:out=run(dst/'evidence')
  except ValueError:
   if invalid:return
   raise
  if invalid:raise AssertionError(f'expected source rejection: {event_id}.{key}')
  if expect and expect not in out:raise AssertionError(f'missing {expect}: {event_id}.{key}: {out}')

if __name__=='__main__':
 assert 'CROSS_TENANT_DEDUP_KEY_COLLISION_REPORTED' in run(ROOT)
 invalids=[
  ('gateway.jsonl','gw-2701','status','202'),
  ('gateway.jsonl','gw-2701','time','2026-10-14T10:20:00'),
  ('outbox.jsonl','out-2702','source','broker'),
  ('broker.jsonl','br-2701','event','imaginary'),
  ('projection.jsonl','pr-2702','coverage','something'),
  ('projection.jsonl','pr-2701','result','unknown'),
  ('context.jsonl','ctx-2703','returned_count',-1),
  ('dedupe.jsonl','dd-2700','unique_fields',[]),
  ('worker.jsonl','wk-2704','dedupe_scope','unknown'),
  ('outbox.jsonl','out-2702','publish_status','maybe'),
  ('order_api.jsonl','api-2703','db_outcome','pendingish'),
  ('worker.jsonl','wk-2702','write_status','maybe'),
 ]
 for p in invalids:mutation(*p,invalid=True)
 alternatives=[
 ('gateway.jsonl','gw-2701','status',500,'GATEWAY_ACCEPTANCE_OUTCOME_CHANGED'),
 ('gateway.jsonl','gw-2702','request_id','wrong','PUBLIC_REQUEST_ID_MISMATCH'),
 ('outbox.jsonl','out-2702','dedupe_key','changed','OUTBOX_PUBLICATION_IDENTITY_CONFLICT'),
 ('broker.jsonl','br-2704','delivery_id','wrong','DELIVERY_IDENTITY_CONFLICT'),
 ('broker.jsonl','br-2703','tenant','cedar','TENANT_ORDER_IDENTITY_CONFLICT'),
 ('worker.jsonl','wk-2704','prior_message_id','nonexistent','DEDUP_CONFLICT_REFERENCE_MISMATCH'),
 ('dedupe.jsonl','dd-2702','prior_message_id','unknown','DEDUP_PRIOR_EVENT_NOT_FOUND'),
 ('dedupe.jsonl','dd-2702','dedupe_key','ship-999','DEDUP_PRIOR_KEY_CONFLICT'),
 ('projection.jsonl','pr-2702','result','present','SUPPRESSION_WITH_PROJECTION_PRESENT_REVIEW'),
 ('projection.jsonl','pr-2701','result','not_found','WRITE_VS_PROJECTION_CONFLICT'),
 ('gateway.jsonl','gw-2705','fulfillment_status','ready','API_VS_LOOKUP_DISAGREEMENT'),
 ('worker.jsonl','wk-2706','delivery_id','other','WORKER_DELIVERY_ID_MISMATCH'),
 ('outbox.jsonl','out-2702','publish_status','failed','PUBLICATION_VS_DELIVERY_CONFLICT'),
 ('order_api.jsonl','api-2703','db_outcome','rolled_back','ACCEPTANCE_VS_ROLLBACK_CONFLICT'),
 ('worker.jsonl','wk-2702','write_status','failed','WORKER_WRITE_NOT_COMMITTED'),
 ('worker.jsonl','wk-2704','tenant','cedar','WORKER_TERMINAL_IDENTITY_CONFLICT'),
 ('worker.jsonl','wk-2704','dedupe_scope','tenant','TENANT_SUPPRESSION_CROSS_TENANT_REFERENCE'),
 ('dedupe.jsonl','dd-2700','key_scope','tenant','POLICY_SCOPE_VS_UNIQUE_FIELDS_CONFLICT'),
 ('worker.jsonl','wk-2704','time','2026-10-14T10:20:01.450Z','WORKER_OUTCOME_CHRONOLOGY_CONFLICT'),
 ('dedupe.jsonl','dd-2702','order_id','ord-other','WORKER_REGISTRY_SUBJECT_CONFLICT'),
 ('gateway.jsonl','gw-2705','status',500,'STATUS_QUERY_NOT_SUCCESSFUL'),
 ('projection.jsonl','pr-2702','coverage','incomplete','PROJECTION_COVERAGE_INCOMPLETE'),
 ]
 for file,eid,key,val,expected in alternatives:mutation(file,eid,key,val,expect=expected)
 print(f'baseline=PASS invalid_source_tests={len(invalids)}/{len(invalids)} evidence_variations={len(alternatives)}/{len(alternatives)}')
