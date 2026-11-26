#!/usr/bin/env python3
"""Negative and valid-alternative tests against a fixed synthetic evidence contract."""
import contextlib,io,json,shutil,tempfile
from pathlib import Path
from investigate import inspect
ROOT=Path(__file__).parent
@contextlib.contextmanager
def changed(source,event_id,mutator):
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'evidence';shutil.copytree(ROOT/'evidence',p)
  filename=p/(source+'.jsonl'); rows=[json.loads(s) for s in filename.read_text().splitlines()]
  matches=[r for r in rows if r['event_id']==event_id]
  if len(matches)!=1:raise AssertionError('not exactly one source event')
  mutator(matches[0]);filename.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
  yield p
def run(path):
 with contextlib.redirect_stdout(io.StringIO()) as capture: finding=inspect(path)
 return finding,capture.getvalue()
base,out=run(ROOT/'evidence')
assert base==['no_checked_cross_source_disagreements_in_supplied_case'],base
assert 'returned_ids=app-2501,app-2502,app-2503' in out
assert 'WATERMARK_PAST_END_NOT_COMPLETENESS_PROOF' in out
print('baseline=PASS')
invalid=[
 ('gateway','gw-2501',lambda r:r.update(event_id='gw-2502')),
 ('gateway','gw-2501',lambda r:r.update(time='bad')),
 ('gateway','gw-2501',lambda r:r.update(source='resolver')),
 ('gateway','gw-2501',lambda r:r.update(environment='stage')),
 ('gateway','gw-2501',lambda r:r.update(status='503')),
 ('application','app-2501',lambda r:r.pop('event')),
 ('collector','col-2501',lambda r:r.update(event_time_start='02:17:00Z')),
 ('collector','col-2501',lambda r:r.update(returned_event_ids='app-2501')),
 ('collector','col-2504',lambda r:r.update(watermark_semantics='guaranteed_complete')),
 ('collector','col-2504',lambda r:r.update(event_time_end='unparseable')),
]
for src,ident,mutate in invalid:
 with changed(src,ident,mutate) as p:
  try: run(p)
  except (ValueError,KeyError,TypeError): pass
  else:raise AssertionError('invalid fixture accepted: '+ident)
print(f'invalid_source_tests={len(invalid)}/{len(invalid)}')
variations=[
 ('application','app-2502',lambda r:r.update(error_code='EAI_NONAME'),'ERROR_CODE_REQUIRES_REASSESSMENT'),
 ('application','app-2502',lambda r:r.update(failure_stage='tcp_connect'),'FAILURE_STAGE_REQUIRES_REASSESSMENT'),
 ('resolver','dns-ev-2501',lambda r:r.update(rcode='NXDOMAIN'),'DNS_RESPONSE_REQUIRES_REASSESSMENT'),
 ('resolver','dns-ev-2501',lambda r:r.update(rcode='NOERROR'),'APPLICATION_RESOLVER_RESULT_DISAGREEMENT'),
 ('collector','col-2501',lambda r:r.update(returned_events=1),'SEARCH_RESULT_COUNT_OR_DUPLICATION_DISAGREEMENT'),
 ('collector','col-2502',lambda r:r.update(source_event_id='app-does-not-exist'),'INGEST_ACK_SOURCE_EVENT_NOT_FOUND'),
 ('collector','col-2501',lambda r:r.update(watermark_time='02:16:00Z'),'FUTURE_WATERMARK_CONFLICT'),
 ('collector','col-2504',lambda r:r.update(returned_event_ids=['app-2501','app-2502','app-2504']),'RETURNED_EVENT_OUTSIDE_QUERY'),
 ('collector','col-2504',lambda r:r.update(returned_event_ids=['app-2501','app-2502','app-9999']),'RETURNED_SOURCE_EVENT_NOT_FOUND'),
 ('application','app-2502',lambda r:r.update(request_id='req-other'),'REQUEST_OPERATION_IDENTITY_DISAGREEMENT'),
 ('application','app-2502',lambda r:r.update(resolver_query_id='dns-missing'),'RESOLVER_EVIDENCE_MISSING_OR_AMBIGUOUS'),
 ('gateway','gw-2501',lambda r:r.update(status=201),'GATEWAY_APPLICATION_OUTCOME_DISAGREEMENT'),
 ('resolver','dns-ev-2501',lambda r:r.update(qname='other.internal.veriqta.example'),'RESOLVER_IDENTITY_DISAGREEMENT'),
 ('application','app-2502',lambda r:r.update(time='2026-10-14T02:14:10.000Z'),'RECORDED_CHRONOLOGY_DISAGREEMENT'),
 ('context','ctx-2502',lambda r:r.update(status=201),None),
 ('resolver','dns-ev-2505',lambda r:r.update(rcode='SERVFAIL'),None),
]
for src,ident,mutate,expected in variations:
 with changed(src,ident,mutate) as p:
  findings,output=run(p)
  if expected and not any(expected in x for x in findings):raise AssertionError(f'{ident} did not find {expected}: {findings}')
  if expected is None and findings!=base:raise AssertionError(f'unrelated evidence altered findings: {findings}')
print(f'valid_variation_tests={len(variations)}/{len(variations)}')
