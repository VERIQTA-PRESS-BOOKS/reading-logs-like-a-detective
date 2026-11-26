#!/usr/bin/env python3
"""VQ-RLD-CASE-024: source-aware read-only correlation. No root-cause inference.
Malformed evidence raises EvidenceError; valid contradictory observations are reported.
"""
import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

class EvidenceError(ValueError):
    pass

CONTRACT = {
    'gateway.jsonl': {'gateway'},
    'orders.jsonl': {'orders-api'},
    'identity.jsonl': {'identity-service'},
    'inventory.jsonl': {'inventory-service'},
    'configuration.jsonl': {'release-manifest', 'runtime-config'},
    'deployment.jsonl': {'deployment-controller'},
    'routing.jsonl': {'canary-router'},
    'context.jsonl': {'inventory-service', 'postgres'},
}

def stamp(value):
    if not isinstance(value, str) or not value.endswith('Z'):
        raise EvidenceError('event time must be a UTC Z string')
    try:
        when = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise EvidenceError('invalid event timestamp: '+str(value)) from exc
    if when.tzinfo is None or when.utcoffset().total_seconds()!=0:
        raise EvidenceError('event time must be UTC')
    return when

def load(root):
    if not root.is_dir(): raise EvidenceError('missing evidence directory')
    rows=[];seen=set()
    for filename, allowed in CONTRACT.items():
        path=root/filename
        if not path.is_file(): raise EvidenceError('missing evidence source '+filename)
        for linenum, line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            try: r=json.loads(line)
            except json.JSONDecodeError as exc: raise EvidenceError(f'{filename}:{linenum} invalid JSON') from exc
            if not isinstance(r,dict): raise EvidenceError('event must be an object')
            for k in ('time','source','event_id','event','environment'):
                if not isinstance(r.get(k),str) or not r[k]: raise EvidenceError(f'{filename}:{linenum} missing/invalid {k}')
            if r['source'] not in allowed:raise EvidenceError(f'{filename}:{linenum} source-file identity conflict')
            r['_stamp']=stamp(r['time']);r['_file']=filename
            key=(r['source'],r['event_id'])
            if key in seen:raise EvidenceError('duplicate source event identity '+str(key))
            seen.add(key)
            # Required field contracts only; unexpected values are not corrupt merely for being surprising.
            required = {
              'request_completed':('request_id','operation_id','route','upstream_revision','status'),
              'order_started':('request_id','operation_id','revision'),
              'inventory_request_sent':('request_id','operation_id','revision','downstream_request_id'),
              'order_rejected':('request_id','operation_id','revision','response_status','downstream_status'),
              'order_created':('request_id','operation_id','revision','response_status'),
              'service_token_issued':('operation_id','request_id','revision','token_id','audience'),
              'authorization_result':('operation_id','downstream_request_id','token_id','decision','http_status','observed_audience','expected_audience'),
              'revision_config':('revision','key','value'),
              'effective_config_observed':('revision','instance','key','value','scope'),
              'traffic_policy_applied':('route','old_revision','new_revision','configured_weight_percent'),
              'rollout_succeeded':('revision','controller_status'),
            }.get(r['event'],())
            for k in required:
                if k not in r or r[k] is None or isinstance(r[k],str) and not r[k]:
                    raise EvidenceError(f'{filename}:{linenum} missing {k} for {r["event"]}')
            if r['event'] in ('request_completed','authorization_result'):
                k='status' if r['event']=='request_completed' else 'http_status'
                if type(r[k]) is not int or not (100<=r[k]<=599):raise EvidenceError('invalid HTTP status')
            rows.append(r)
    return rows

def investigate(root):
    rows=load(root)
    findings=[]
    def flag(code,op,detail): findings.append({'code':code,'operation':op,'detail':detail})
    scoped=[r for r in rows if r['source']=='gateway' and r['event']=='request_completed'
            and r['route']=='POST /orders' and r['environment']=='prod']
    if not scoped:raise EvidenceError('no production order gateway observations')
    controls=[r for r in rows if r['event']=='rollout_succeeded']
    routes=[r for r in rows if r['event']=='traffic_policy_applied']
    for c in controls:
        if c['environment']=='prod' and not any(x['new_revision']==c['revision'] for x in routes):
            flag('ROUTING_SOURCE_NOT_LINKED','deployment',c['event_id'])
    report=[]
    for g in sorted(scoped,key=lambda x:x['_stamp']):
        op=g['operation_id']; eid=g['request_id']; revision=g['upstream_revision']
        chain={'operation_id':op,'request_id':eid,'revision':revision,'gateway_status':g['status'],'event_id':g['event_id']}
        o=[r for r in rows if r['source']=='orders-api' and r.get('operation_id')==op and r['environment']=='prod']
        issue=[r for r in rows if r['source']=='identity-service' and r.get('operation_id')==op and r['environment']=='prod']
        inv=[r for r in rows if r['source']=='inventory-service' and r.get('operation_id')==op and r.get('event')=='authorization_result' and r['environment']=='prod']
        other=[r for r in rows if r.get('operation_id')==op and r['environment']!='prod' and r['source'] in ('orders-api','identity-service','inventory-service')]
        if other:flag('CROSS_ENVIRONMENT_RECORD_EXCLUDED',op,','.join(x['event_id'] for x in other))
        def one(items,event,code):
            matched=[x for x in items if x['event']==event]
            if len(matched)!=1:flag(code,op,f'{event}: found {len(matched)}')
            return matched[0] if len(matched)==1 else None
        started=one(o,'order_started','APPLICATION_LIFECYCLE_INCOMPLETE')
        sent=one(o,'inventory_request_sent','APPLICATION_LIFECYCLE_INCOMPLETE')
        ends=[x for x in o if x['event'] in ('order_rejected','order_created')]
        if len(ends)!=1:flag('APPLICATION_LIFECYCLE_INCOMPLETE',op,f'final events={len(ends)}')
        end=ends[0] if len(ends)==1 else None
        token=one(issue,'service_token_issued','TOKEN_ISSUANCE_MISSING_OR_AMBIGUOUS')
        auth=one(inv,'authorization_result','INVENTORY_AUTHORIZATION_MISSING_OR_AMBIGUOUS')
        for event in (*o,*issue):
            if event.get('request_id') != eid:flag('PUBLIC_REQUEST_ID_CONFLICT',op,event['event_id'])
            if event.get('revision')!=revision:flag('REVISION_IDENTITY_CONFLICT',op,event['event_id'])
        if not o and any(r.get('request_id')==eid and r['source']=='orders-api' for r in rows):
            flag('APPLICATION_OPERATION_ID_CONFLICT',op,'request appears under another operation')
        if not issue and any(r.get('request_id')==eid and r['source']=='identity-service' for r in rows):
            flag('TOKEN_OPERATION_ID_CONFLICT',op,'request appears under another operation')
        if auth and sent and auth['downstream_request_id']!=sent['downstream_request_id']:
            flag('DOWNSTREAM_REQUEST_ID_CONFLICT',op,f'{sent["downstream_request_id"]}!={auth["downstream_request_id"]}')
        if auth and token and auth['token_id']!=token['token_id']:
            flag('TOKEN_IDENTITY_CONFLICT',op,f'{token["token_id"]}!={auth["token_id"]}')
        if auth and token and auth['observed_audience']!=token['audience']:
            flag('TOKEN_AUDIENCE_DISAGREEMENT',op,f'{token["audience"]}!={auth["observed_audience"]}')
        if auth and ((auth['decision']=='allow' and auth['http_status']>=400) or
                    (auth['decision']=='deny' and auth['http_status']<400)):
            flag('AUTHORIZATION_OUTCOME_CONFLICT',op,f'{auth["decision"]}/{auth["http_status"]}')
        if auth and token and auth['decision']=='deny' and auth.get('reason')=='audience_mismatch' and token['audience']==auth['expected_audience']:
            flag('DENIAL_REASON_CONFLICT',op,'reported audience equals expected audience')
        if end and end['response_status']!=g['status']:
            flag('APPLICATION_GATEWAY_OUTCOME_CONFLICT',op,f'{end["response_status"]}!={g["status"]}')
        if end and auth and end.get('downstream_status') is not None and end['downstream_status']!=auth['http_status']:
            flag('APPLICATION_DOWNSTREAM_STATUS_CONFLICT',op,f'{end["downstream_status"]}!={auth["http_status"]}')
        if auth and end and auth['decision']=='deny' and end['event']=='order_created':
            flag('DENIED_DOWNSTREAM_BUT_ORDER_CREATED',op,'different source outcomes')
        if auth and end and auth['decision']=='allow' and end['event']=='order_rejected':
            flag('ALLOWED_DOWNSTREAM_BUT_ORDER_REJECTED',op,'different source outcomes')
        if started and sent and token and auth and end:
            seq=[started['_stamp'],token['_stamp'],sent['_stamp'],auth['_stamp'],end['_stamp'],g['_stamp']]
            if seq!=sorted(seq):flag('CHRONOLOGY_CONFLICT',op,'source timestamps not ordered under synthetic clock contract')
        for e in (token,auth):
            if e and e['environment']!=g['environment']:flag('ENVIRONMENT_CONFLICT',op,e['event_id'])
        if token:
            chain['token_id']=token['token_id'];chain['issued_audience']=token['audience']
            config=[r for r in rows if r['event']=='revision_config' and r.get('revision')==revision
                    and r['environment']=='prod' and r.get('key')=='INVENTORY_TOKEN_AUDIENCE']
            if len(config)==1 and config[0]['value']!=token['audience']:
                flag('DECLARED_RUNTIME_BEHAVIOR_DISAGREEMENT',op,f'{config[0]["value"]}!={token["audience"]}')
        if auth:
            chain['inventory_decision']=auth['decision'];chain['inventory_status']=auth['http_status']
            chain['observed_audience']=auth['observed_audience']
        report.append(chain)
    result={'raw_records':len(rows),'source_files':len(CONTRACT),'operations':report,'findings':findings,
      'scope':'sample_only','attribution':'UNRESOLVED_OUTSIDE_OBSERVED_REQUESTS','recovery':'NOT_OBSERVED'}
    return result

def present(result):
    print(f'raw_records={result["raw_records"]} source_files={result["source_files"]} scoped_operations={len(result["operations"])}')
    for op in result['operations']:
        print(f'{op["operation_id"]} revision={op["revision"]} gateway={op["gateway_status"]} token_aud={op.get("issued_audience","UNKNOWN")} inventory_decision={op.get("inventory_decision","UNKNOWN")} inventory_status={op.get("inventory_status","UNKNOWN")}')
    if not result['findings']:print('correlation_findings=NONE_FOR_SUPPLIED_SAMPLE')
    else:
        for item in result['findings']:print(f'FINDING {item["code"]} operation={item["operation"]} detail={item["detail"]}')
    print('fleet_wide_attribution=NOT_ESTABLISHED recovery=NOT_OBSERVED')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',nargs='?',type=Path,default=Path(__file__).parent/'evidence')
    args=parser.parse_args()
    try: present(investigate(args.directory))
    except EvidenceError as exc:parser.exit(2,'UNUSABLE_EVIDENCE: '+str(exc)+'\n')
