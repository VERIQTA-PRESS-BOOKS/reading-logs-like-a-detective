#!/usr/bin/env python3
"""Create original, synthetic Case File 002 JSONL evidence; local only."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'evidence'; OUT.mkdir(exist_ok=True)
def e(t,id,kind,**kw):return dict(time='2026-10-14T'+t+'Z',environment='prod',event_id=id,event=kind,**kw)
data={
'gateway':[
e('02:14:12.000','gw-2501','request_completed',request_id='req-2501',operation_id='invoice-2501',route='POST /invoices',upstream='billing-api',status=503),
e('02:14:31.000','gw-2502','request_completed',request_id='req-2502',operation_id='invoice-2502',route='POST /invoices',upstream='billing-api',status=503),
e('02:15:03.000','gw-2503','request_completed',request_id='req-2503',operation_id='health-2503',route='GET /ready',upstream='billing-api',status=200),
e('02:16:08.000','gw-2504','request_completed',request_id='req-2504',operation_id='invoice-2504',route='POST /invoices',upstream='billing-api',status=201)],
'application':[
e('02:14:11.000','app-2501','invoice_started',request_id='req-2501',operation_id='invoice-2501',instance='billing-api-2'),
e('02:14:11.400','app-2502','dependency_resolve_failed',request_id='req-2501',operation_id='invoice-2501',instance='billing-api-2',dependency_host='tax.internal.veriqta.example',resolver_query_id='dns-2501',error_code='EAI_AGAIN',failure_stage='name_resolution'),
e('02:14:11.800','app-2503','invoice_failed',request_id='req-2501',operation_id='invoice-2501',instance='billing-api-2',response_status=503),
e('02:14:30.000','app-2504','invoice_started',request_id='req-2502',operation_id='invoice-2502',instance='billing-api-2'),
e('02:14:30.430','app-2505','dependency_resolve_failed',request_id='req-2502',operation_id='invoice-2502',instance='billing-api-2',dependency_host='tax.internal.veriqta.example',resolver_query_id='dns-2502',error_code='EAI_AGAIN',failure_stage='name_resolution'),
e('02:14:30.800','app-2506','invoice_failed',request_id='req-2502',operation_id='invoice-2502',instance='billing-api-2',response_status=503),
e('02:16:07.100','app-2507','invoice_started',request_id='req-2504',operation_id='invoice-2504',instance='billing-api-2'),
e('02:16:07.320','app-2508','dependency_resolve_succeeded',request_id='req-2504',operation_id='invoice-2504',instance='billing-api-2',dependency_host='tax.internal.veriqta.example',resolver_query_id='dns-2504'),
e('02:16:07.850','app-2509','invoice_created',request_id='req-2504',operation_id='invoice-2504',instance='billing-api-2',response_status=201)],
'resolver':[
e('02:14:11.350','dns-ev-2501','dns_answer',resolver_query_id='dns-2501',client_instance='billing-api-2',qname='tax.internal.veriqta.example',rcode='SERVFAIL',upstream_result='timeout_reported'),
e('02:14:30.350','dns-ev-2502','dns_answer',resolver_query_id='dns-2502',client_instance='billing-api-2',qname='tax.internal.veriqta.example',rcode='SERVFAIL',upstream_result='timeout_reported'),
e('02:14:45.000','dns-ev-2503','dns_answer',resolver_query_id='dns-bg-2503',client_instance='batch-worker-1',qname='storage.internal.veriqta.example',rcode='NOERROR',upstream_result='response'),
e('02:16:07.240','dns-ev-2504','dns_answer',resolver_query_id='dns-2504',client_instance='billing-api-2',qname='tax.internal.veriqta.example',rcode='NOERROR',upstream_result='response')],
'collector':[
e('02:15:05.000','col-2501','search_completed',query_id='search-2501',source='central-log-store',filter='application invoice-2501',event_time_start='02:14:00Z',event_time_end='02:15:00Z',returned_events=0,watermark_time='02:13:59Z'),
e('02:17:10.000','col-2502','ingest_ack',source='central-log-store',source_event_id='app-2502',ingest_time='2026-10-14T02:17:10Z'),
e('02:17:11.000','col-2503','ingest_ack',source='central-log-store',source_event_id='app-2505',ingest_time='2026-10-14T02:17:11Z'),
e('02:18:00.000','col-2504','search_completed',query_id='search-2502',source='central-log-store',filter='application invoice-2501',event_time_start='02:14:00Z',event_time_end='02:15:00Z',returned_events=3,watermark_time='02:17:40Z')],
'alerts':[
e('02:14:35.000','al-2501','alert_fired',rule='billing_invoice_5xx',window='02:14:00Z/02:14:35Z',status='firing'),
e('02:16:18.000','al-2502','alert_resolved',rule='billing_invoice_5xx',status='resolved',resolution='threshold_cleared'),
e('02:16:21.000','al-2503','incident_acknowledged',actor='veriqta-oncall',status='investigating',manual_mitigation_recorded=False)],
'change':[
e('02:13:30.000','chg-2501','change_lookup',scope='billing-api changes 02:00-02:15 UTC',result='none_recorded'),
e('02:16:45.000','chg-2502','action_lookup',scope='authorized mitigations 02:14-02:16 UTC',result='none_recorded')],
'context':[
e('02:14:22.000','ctx-2501','health_probe',service='billing-api',instance='billing-api-2',probe='/ready',status=200,checks='local_process_only'),
e('02:14:25.000','ctx-2502','payment_success',service='payment-service',operation_id='payment-2502',status=200),
e('02:16:22.000','ctx-2503','dns_test',service='diag-worker',qname='tax.internal.veriqta.example',rcode='NOERROR',scope='one_later_query')]
}
# Publication revision: explicit, scoped search-result identities and ingest provenance.
# `watermark_time` means progress indication, NOT completeness certification.
lookup={r['event_id']:r for a in data.values() for r in a}
for r in data['collector']:
    if r['event']=='search_completed':
        r['returned_event_ids']=[] if r['event_id']=='col-2501' else ['app-2501','app-2502','app-2503']
        r['watermark_scope']='application:prod:central-log-store'
        r['watermark_semantics']='progress_only'
        r['query_type']='event_time_filtered'
# Ingestion acks are explicitly for the three results, and the second invoice's failure.
data['collector'] += [
 e('02:17:09.000','col-2505','ingest_ack',source='central-log-store',source_event_id='app-2501',ingest_time='2026-10-14T02:17:09Z'),
 e('02:17:12.000','col-2506','ingest_ack',source='central-log-store',source_event_id='app-2503',ingest_time='2026-10-14T02:17:12Z')]
# Same billing instance, unrelated hostname: prevents universal resolver-outage claims.
data['resolver'].append(e('02:14:22.300','dns-ev-2505','dns_answer',resolver_query_id='dns-bg-2505',client_instance='billing-api-2',qname='metrics.internal.veriqta.example',rcode='NOERROR',upstream_result='response'))

for name,rows in data.items():
  with (OUT/(name+'.jsonl')).open('w') as f:
    for r in rows:
      r['source']=name
      f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
lines=[]
for p in sorted(OUT.glob('*.jsonl')):
  lines.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  evidence/'+p.name)
(ROOT/'evidence.sha256').write_text('\n'.join(lines)+'\n')
print('records',sum(map(len,data.values())),'sources',len(data))
