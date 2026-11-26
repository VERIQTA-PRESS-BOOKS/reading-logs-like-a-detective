#!/usr/bin/env python3
"""Source-aware, read-only reconstruction of synthetic Case File 002.
Valid contradictory observations are FINDINGS; malformed source data are errors.
No live DNS, cloud, network or remediation operations.
"""
import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

FILES = {'gateway','application','resolver','collector','alerts','change','context'}
EVENTS = {
 'gateway': {'request_completed'},
 'application': {'invoice_started','dependency_resolve_failed','dependency_resolve_succeeded','invoice_failed','invoice_created'},
 'resolver': {'dns_answer'},
 'collector': {'search_completed','ingest_ack'},
 'alerts': {'alert_fired','alert_resolved','incident_acknowledged'},
 'change': {'change_lookup','action_lookup'},
 'context': {'health_probe','payment_success','dns_test'},
}
REQUIRED={
 'request_completed':('request_id','operation_id','route','status'),
 'invoice_started':('request_id','operation_id','instance'),
 'dependency_resolve_failed':('request_id','operation_id','instance','resolver_query_id','dependency_host','error_code','failure_stage'),
 'dependency_resolve_succeeded':('request_id','operation_id','instance','resolver_query_id','dependency_host'),
 'invoice_failed':('request_id','operation_id','response_status'),
 'invoice_created':('request_id','operation_id','response_status'),
 'dns_answer':('resolver_query_id','client_instance','qname','rcode'),
 'search_completed':('query_id','query_type','filter','event_time_start','event_time_end','returned_events','returned_event_ids','watermark_time','watermark_scope','watermark_semantics'),
 'ingest_ack':('source_event_id','ingest_time'),
}

def parse_time(value):
 if not isinstance(value,str) or not value.endswith('Z'):
  raise ValueError('timestamp must be ISO8601 with Z')
 try: t=datetime.fromisoformat(value.replace('Z','+00:00'))
 except ValueError as exc: raise ValueError('invalid ISO8601 timestamp') from exc
 if t.tzinfo != timezone.utc: raise ValueError('timestamp must be UTC')
 return t

def clock(short):
 if not isinstance(short,str) or len(short)<9 or not short.endswith('Z'):
  raise ValueError('invalid UTC time-of-day')
 return parse_time('2026-10-14T'+short)

def load(directory):
 rows=[]; seen=set()
 for source in sorted(FILES):
  path=Path(directory)/(source+'.jsonl')
  if not path.is_file(): raise ValueError('missing evidence source: '+path.name)
  for n,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
   try:
    record=json.loads(line)
    if not isinstance(record,dict): raise ValueError('source record must be a JSON object')
    for key in ('event_id','event','source','environment','time'):
     if not isinstance(record.get(key),str) or not record[key]: raise ValueError('missing/invalid '+key)
    if record['source']!=source: raise ValueError('source filename mismatch')
    if record['event'] not in EVENTS[source]: raise ValueError('event/source contract mismatch')
    if record['environment']!='prod': raise ValueError('outside production evidence scope')
    record['_when']=parse_time(record['time'])
    identity=(source,record['event_id'])
    if identity in seen: raise ValueError('duplicate source event identity')
    seen.add(identity)
    for key in REQUIRED.get(record['event'],()):
     if key not in record or record[key] is None or record[key]=='': raise ValueError('missing '+key)
    for key in ('status','response_status'):
     if key in record and (record['event']=='request_completed' or key=='response_status' or record['event'] in {'health_probe','payment_success'}) and (type(record[key]) is not int or not (100<=record[key]<=599)):
      raise ValueError('invalid HTTP status')
    if record['event']=='dns_answer' and record['rcode'] not in {'SERVFAIL','NOERROR','NXDOMAIN','REFUSED','FORMERR'}:
     raise ValueError('unsupported resolver response code')
    if record['event']=='search_completed':
     if clock(record['event_time_start']) > clock(record['event_time_end']):
      raise ValueError('inverted search time interval')
     if not isinstance(record['returned_event_ids'],list) or not all(isinstance(x,str) for x in record['returned_event_ids']):
      raise ValueError('returned_event_ids must be a list of strings')
     if type(record['returned_events']) is not int or record['returned_events']<0:
      raise ValueError('returned_events must be a nonnegative integer')
     if record['query_type']!='event_time_filtered': raise ValueError('unknown query type')
     if record['watermark_semantics']!='progress_only': raise ValueError('unrecognized watermark contract')
     if record['watermark_scope']!='application:prod:central-log-store': raise ValueError('watermark scope mismatch')
     clock(record['watermark_time'])
    if record['event']=='ingest_ack': parse_time(record['ingest_time'])
    rows.append(record)
   except (ValueError,TypeError,KeyError) as exc:
    raise ValueError(f'{path.name}:{n}: {exc}') from exc
 return rows

def inspect(directory):
 rows=load(directory); findings=[]; lines=[]
 def note(s): findings.append(s)
 app={r['event_id']:r for r in rows if r['source']=='application'}
 gateway=[r for r in rows if r['source']=='gateway' and r.get('route')=='POST /invoices']
 for g in sorted(gateway,key=lambda r:r['_when']):
  op,req=g['operation_id'],g['request_id']
  # Locate matching and disagreeing records; do not mistake conflicting IDs for absence.
  related=[r for r in app.values() if r.get('request_id')==req or r.get('operation_id')==op]
  if any(r.get('operation_id')!=op or r.get('request_id')!=req for r in related):
   note(f'{op}:REQUEST_OPERATION_IDENTITY_DISAGREEMENT')
  selected=[r for r in related if r.get('request_id')==req and r.get('operation_id')==op]
  group=lambda names: [r for r in selected if r['event'] in names]
  starts=group({'invoice_started'}); resolves=group({'dependency_resolve_failed','dependency_resolve_succeeded'}); ends=group({'invoice_failed','invoice_created'})
  if len(starts)!=1 or len(resolves)!=1 or len(ends)!=1:
   note(f'{op}:APPLICATION_SEQUENCE_INCOMPLETE_OR_AMBIGUOUS')
   lines.append(f'{op} gateway={g["status"]} application=INCOMPLETE')
   continue
  start,resolve,end=starts[0],resolves[0],ends[0]
  if any(r.get('instance')!=start.get('instance') for r in (resolve,end) if r.get('instance') is not None): note(f'{op}:INSTANCE_DISAGREEMENT')
  if end['response_status']!=g['status']: note(f'{op}:GATEWAY_APPLICATION_OUTCOME_DISAGREEMENT')
  if not start['_when']<=resolve['_when']<=end['_when']<=g['_when']: note(f'{op}:RECORDED_CHRONOLOGY_DISAGREEMENT')
  if resolve['event']=='dependency_resolve_failed':
   if resolve.get('failure_stage')!='name_resolution':note(f'{op}:FAILURE_STAGE_REQUIRES_REASSESSMENT')
   if resolve.get('error_code')!='EAI_AGAIN':note(f'{op}:ERROR_CODE_REQUIRES_REASSESSMENT')
  dns=[r for r in rows if r['source']=='resolver' and r.get('resolver_query_id')==resolve['resolver_query_id']]
  if len(dns)!=1:
   note(f'{op}:RESOLVER_EVIDENCE_MISSING_OR_AMBIGUOUS')
   lines.append(f'{op} gateway={g["status"]} application={end["event"]} resolver=MISSING_OR_AMBIGUOUS')
   continue
  d=dns[0]
  if d['client_instance']!=start['instance'] or d['qname']!=resolve['dependency_host']: note(f'{op}:RESOLVER_IDENTITY_DISAGREEMENT')
  if not start['_when']<=d['_when']<=resolve['_when']: note(f'{op}:RESOLVER_CHRONOLOGY_DISAGREEMENT')
  if resolve['event']=='dependency_resolve_succeeded' and d['rcode']!='NOERROR': note(f'{op}:APPLICATION_RESOLVER_RESULT_DISAGREEMENT')
  if resolve['event']=='dependency_resolve_failed' and d['rcode']=='NOERROR': note(f'{op}:APPLICATION_RESOLVER_RESULT_DISAGREEMENT')
  if resolve['event']=='dependency_resolve_failed' and d['rcode'] not in {'SERVFAIL','NOERROR'}: note(f'{op}:DNS_RESPONSE_REQUIRES_REASSESSMENT')
  if (resolve['event']=='dependency_resolve_failed' and end['event']=='invoice_created') or (resolve['event']=='dependency_resolve_succeeded' and end['event']=='invoice_failed'):
   note(f'{op}:APPLICATION_LIFECYCLE_OUTCOME_REQUIRES_REASSESSMENT')
  lines.append(f'{op} gateway={g["status"]} application={end["event"]} resolve={resolve["event"]} error={resolve.get("error_code","none")} stage={resolve.get("failure_stage","none")} resolver_rcode={d["rcode"]} events={g["event_id"]},{resolve["event_id"]},{d["event_id"]}')
 # The collector's watermark is a progress indicator, not completeness certification.
 acknowledgments={}
 for ack in [x for x in rows if x['source']=='collector' and x['event']=='ingest_ack']:
  target=app.get(ack['source_event_id'])
  if target is None:
   note(f'{ack["event_id"]}:INGEST_ACK_SOURCE_EVENT_NOT_FOUND');continue
  at=parse_time(ack['ingest_time'])
  if at<target['_when'] or abs((at-ack['_when']).total_seconds())>1:
   note(f'{ack["event_id"]}:INGEST_TIME_CONFLICT')
  if ack['source_event_id'] in acknowledgments: note(f'{ack["event_id"]}:DUPLICATE_INGEST_ACK')
  acknowledgments[ack['source_event_id']]=at
 for q in sorted((x for x in rows if x['source']=='collector' and x['event']=='search_completed'),key=lambda r:r['_when']):
  start,end,mark=map(clock,(q['event_time_start'],q['event_time_end'],q['watermark_time']))
  if mark>q['_when']:note(f'{q["event_id"]}:FUTURE_WATERMARK_CONFLICT')
  values=q['returned_event_ids']
  if len(values)!=q['returned_events'] or len(values)!=len(set(values)):
   note(f'{q["event_id"]}:SEARCH_RESULT_COUNT_OR_DUPLICATION_DISAGREEMENT')
  # Synthetic query-language contract: 'application invoice-2501' => exact operation on application events.
  filter_text=q['filter'].split(' ')
  if len(filter_text)!=2 or filter_text[0]!='application' or not filter_text[1].startswith('invoice-'):
   note(f'{q["event_id"]}:SEARCH_FILTER_UNRECOGNIZED')
  else:
   for ident in values:
    source=app.get(ident)
    if source is None:
     note(f'{q["event_id"]}:RETURNED_SOURCE_EVENT_NOT_FOUND:{ident}');continue
    if source.get('operation_id')!=filter_text[1] or not start<=source['_when']<=end:
     note(f'{q["event_id"]}:RETURNED_EVENT_OUTSIDE_QUERY:{ident}')
    if ident not in acknowledgments:
     note(f'{q["event_id"]}:RETURNED_EVENT_INGEST_PROVENANCE_MISSING:{ident}')
    elif acknowledgments[ident]>q['_when']:
     note(f'{q["event_id"]}:RETURNED_BEFORE_INGEST:{ident}')
  state='INSUFFICIENT_WATERMARK' if mark<end else 'WATERMARK_PAST_END_NOT_COMPLETENESS_PROOF'
  lines.append(f'{q["event_id"]} search_returned={q["returned_events"]} returned_ids={",".join(values) or "none"} coverage={state}')
 # Focus only on recorded alert state. Never turn alert resolution into causal evidence.
 if any(r['event']=='alert_resolved' for r in rows if r['source']=='alerts'):
  lines.append('alert_state=RESOLVED_REPORTED; root_trigger=NOT_ESTABLISHED')
 lines.append(f'raw_records={len(rows)} source_files={len(FILES)}')
 if not findings: findings.append('no_checked_cross_source_disagreements_in_supplied_case')
 lines.append('findings='+';'.join(findings))
 for line in lines: print(line)
 return findings

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('evidence_dir',type=Path)
 args=parser.parse_args()
 inspect(args.evidence_dir)
