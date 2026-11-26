#!/usr/bin/env python3
"""Generate original, fictional security-investigation logs; never overwrite evidence."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'
DAY='2026-10-14T'
def ev(ts, source, event_id, kind, **data):
    return dict(time=DAY+ts+'Z', source=source, event_id=event_id, kind=kind, environment='prod', **data)
DATA={
 'identity.jsonl':[
  ev('10:11:00.000','identity','id-01','login_failed',account_id='analyst-07',source_ip='198.51.100.84',reason='incorrect_password'),
  ev('10:11:20.000','identity','id-02','login_success',account_id='analyst-07',session_id='sess-4a',source_ip='198.51.100.84',auth_method='password+webauthn',mfa_result='success'),
  ev('10:14:30.000','identity','id-03','session_revoked',account_id='analyst-07',session_id='sess-4a',reason='security-review',actor_id='security-operator'),
 ],
 'access.jsonl':[
  ev('10:11:35.030','api-gateway','gw-01','request',account_id='analyst-07',session_id='sess-4a',request_id='req-22a',source_ip='198.51.100.84',method='POST',route='/exports',status=202,bytes_sent=164),
  ev('10:12:20.000','api-gateway','gw-02','request',account_id='analyst-07',session_id='sess-4a',request_id='req-22b',source_ip='198.51.100.84',method='GET',route='/exports/exp-22a/status',status=200,bytes_sent=210),
  ev('10:10:50.000','api-gateway','gw-03','request',account_id='svc-backup',session_id='batch-maint-17',request_id='req-backup',source_ip='192.0.2.55',method='POST',route='/backups',status=202,bytes_sent=150),
 ],
 'application.jsonl':[
  ev('10:11:35.015','reporting-api','app-01','export_requested',account_id='analyst-07',session_id='sess-4a',request_id='req-22a',export_id='exp-22a',dataset='billing-summary',rows_requested=1200),
  ev('10:12:00.000','export-worker','app-02','export_completed',export_id='exp-22a',job_id='job-22a',artifact_ref='artifact:exp-22a',rows_reported=1200),
  ev('10:12:09.000','reporting-api','app-03','download_link_issued',account_id='analyst-07',session_id='sess-4a',export_id='exp-22a',link_id='link-22a'),
 ],
 'authorization.jsonl':[
  ev('10:11:35.010','authz','az-01','policy_decision',account_id='analyst-07',session_id='sess-4a',request_id='req-22a',permission='reports.export',resource='billing-summary',decision='allow',policy_revision='pol-9'),
  ev('10:11:36.000','authz','az-02','policy_decision',account_id='analyst-07',session_id='sess-4a',request_id='req-22c',permission='accounts.admin',decision='deny',policy_revision='pol-9'),
 ],
 'change.jsonl':[
  ev('10:10:30.000','change-registry','chg-01','change_approved',change_id='CHG-2201',principal_id='svc-backup',action='scheduled_backup',window_start=DAY+'10:00:00Z',window_end=DAY+'10:30:00Z'),
  ev('10:12:30.000','change-registry','chg-02','approval_lookup',account_id='analyst-07',action='billing-summary-export',result='no_matching_record',search_scope='registered_changes_at_10:12:30Z'),
 ],
 'artifact.jsonl':[
  ev('10:12:00.100','artifact-index','art-01','artifact_present',artifact_ref='artifact:exp-22a',sha256='a'*64,size_bytes=128400,storage_scope='veriqta-artifact-store'),
  ev('10:12:50.000','artifact-index','art-02','artifact_access_audit',artifact_ref='artifact:exp-22a',result='no_event_returned',query_start=DAY+'10:12:00Z',query_end=DAY+'10:12:50Z',coverage='incomplete'),
 ]
}
def main():
    if ROOT.exists():
        if any(ROOT.iterdir()): raise SystemExit('Preserved evidence exists. Use a clean directory.')
    ROOT.mkdir(exist_ok=True)
    for name,events in DATA.items():
        with (ROOT/name).open('w',encoding='utf-8') as f:
            for record in events:f.write(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n')
    print(f'sources={len(DATA)} records={sum(map(len,DATA.values()))}')
if __name__=='__main__':main()
