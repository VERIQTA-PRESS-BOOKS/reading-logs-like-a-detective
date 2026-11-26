#!/usr/bin/env python3
"""Read-only source-led reconstruction for original synthetic VERIQTA case 003."""
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
FILES={'gateway':'gateway','application':'payment-api','pool':'payment-pool','checkout':'payment-api','risk':'risk-service','database':'postgres-audit','changes':'change-registry'}

# Synthetic-source contracts: explicit schema, not native provider exports.
EVENTS={
 'gateway':{'request_completed'},
 'application':{'payment_started','pool_acquire_timeout','pool_acquire_succeeded','payment_failed','payment_committed'},
 'pool':{'pool_snapshot'},
 'checkout':{'connection_borrowed','risk_call_started','connection_returned'},
 'risk':{'risk_request_accepted','risk_response_sent'},
 'database':{'database_snapshot','connection_probe','statement_observed'},
 'changes':{'release_record','action_lookup'},
}
REQUIRED={
 'request_completed':('request_id','operation_id','route','status'),
 'payment_started':('request_id','operation_id','instance'),
 'pool_acquire_timeout':('request_id','operation_id','pool','wait_ms','connection_acquired'),
 'pool_acquire_succeeded':('request_id','operation_id','pool','connection_acquired'),
 'payment_failed':('request_id','operation_id','response_status'),
 'payment_committed':('request_id','operation_id','response_status'),
 'pool_snapshot':('pool','instance','configured_max','checked_out','idle','pending'),
 'connection_borrowed':('connection_id','operation_id','instance'),
 'risk_call_started':('connection_id','operation_id','risk_request_id','connection_still_borrowed'),
 'connection_returned':('connection_id','operation_id'),
 'risk_request_accepted':('risk_request_id','operation_id'),
 'risk_response_sent':('risk_request_id','operation_id','status'),
 'database_snapshot':('instance','scope','sampled_sessions','active_queries','idle_sessions','wait_event_type','wait_event'),
 'connection_probe':('instance','outcome','scope'),
 'statement_observed':('instance',),
 'release_record':('revision','component','change','scope'),
 'action_lookup':('result','scope'),
}
def validate_record(e,name):
    kind=e['event']
    if kind not in EVENTS[name]:raise ValueError('event not permitted for source: '+kind)
    for k in REQUIRED[kind]:
        if k not in e or e[k] is None or (isinstance(e[k],str) and not e[k]):
            raise ValueError('missing required '+kind+'.'+k)
    if kind in ('request_completed','risk_response_sent','payment_failed','payment_committed'):
        k='response_status' if kind in ('payment_failed','payment_committed') else 'status'
        if type(e[k]) is not int or not 100<=e[k]<=599:raise ValueError('invalid HTTP status '+k)
    if kind=='database_snapshot':
        for k in ('sampled_sessions','active_queries','idle_sessions'):
            if type(e[k]) is not int or e[k]<0:raise ValueError('invalid database snapshot '+k)
        if e['active_queries']+e['idle_sessions']>e['sampled_sessions']:
            raise ValueError('database sampled state counts exceed total')
    if kind=='pool_snapshot':
        for k in ('configured_max','checked_out','idle','pending'):
            if type(e[k]) is not int or e[k]<0:raise ValueError('invalid pool snapshot field '+k)
        if e['configured_max']<1:raise ValueError('invalid pool maximum')
    if kind=='pool_acquire_timeout':
        if type(e['wait_ms']) is not int or e['wait_ms']<0:raise ValueError('invalid wait_ms')
    if kind in ('pool_acquire_timeout','pool_acquire_succeeded') and type(e['connection_acquired']) is not bool:
        raise ValueError('connection_acquired must be boolean')
    if kind=='risk_call_started' and type(e['connection_still_borrowed']) is not bool:
        raise ValueError('connection_still_borrowed must be boolean')
    if kind=='connection_probe' and e['outcome'] not in ('success','failure','timeout'):
        raise ValueError('invalid connection probe outcome')

def timestamp(s):
    if not isinstance(s,str) or not s.endswith('Z'): raise ValueError('timestamp must be UTC Z')
    try: return datetime.fromisoformat(s.replace('Z','+00:00'))
    except ValueError as e: raise ValueError('invalid timestamp') from e

def load(folder):
    folder=Path(folder); out=[]; ids=set()
    for name,source in FILES.items():
        path=folder/(name+'.jsonl')
        if not path.is_file(): raise ValueError(f'missing required evidence file {path.name}')
        for no,line in enumerate(path.read_text().splitlines(),1):
            try:
                e=json.loads(line)
                if not isinstance(e,dict): raise ValueError('not a JSON object')
                for key in ('source','event_id','time','environment','event'):
                    if not isinstance(e.get(key),str) or not e[key]: raise ValueError('missing '+key)
                if e['source']!=source or e['environment']!='prod': raise ValueError('source/environment mismatch')
                if e['event_id'] in ids: raise ValueError('duplicate event identifier')
                ids.add(e['event_id']);e['_when']=timestamp(e['time']);e['_origin']=f'{name}.jsonl:{no}';validate_record(e,name)
                if name=='gateway' and (type(e.get('status')) is not int or not 100<=e['status']<=599):raise ValueError('invalid gateway status')
                if e['event']=='pool_snapshot':
                    for k in ('configured_max','checked_out','idle','pending'):
                        if type(e.get(k)) is not int or e[k]<0: raise ValueError('invalid pool snapshot field '+k)
                out.append(e)
            except (ValueError,TypeError) as x:raise ValueError(f'{path.name}:{no}: {x}') from x
    return out

def inspect(folder):
    rows=load(folder);finding=[];n=Counter(x['source'] for x in rows)
    byid={x['event_id']:x for x in rows}
    gw=[x for x in rows if x['source']=='gateway' and x.get('route')=='POST /payments']
    for req in sorted(gw,key=lambda x:x['_when']):
        rid=req.get('request_id');op=req.get('operation_id')
        apps=[x for x in rows if x['source']=='payment-api' and x.get('request_id')==rid and x['event'] in ('payment_started','pool_acquire_timeout','pool_acquire_succeeded','payment_failed','payment_committed')]
        other=[x for x in rows if x['source']=='payment-api' and x.get('operation_id')==op and x.get('request_id')!=rid and x['event'] in ('payment_started','pool_acquire_timeout','pool_acquire_succeeded','payment_failed','payment_committed')]
        if other: finding.append(f'{op}:PUBLIC_REQUEST_ID_DISAGREEMENT')
        for a in apps:
            if a.get('operation_id')!=op: finding.append(f'{op}:OPERATION_ID_DISAGREEMENT')
        kinds=Counter(a['event'] for a in apps)
        for needed in ('payment_started',):
            if kinds[needed]!=1: finding.append(f'{op}:INCOMPLETE_APPLICATION_LIFECYCLE:{needed}')
        terminal=[a for a in apps if a['event'] in ('payment_failed','payment_committed')]
        if len(terminal)!=1: finding.append(f'{op}:INCOMPLETE_FINAL_APPLICATION_OUTCOME')
        else:
            if terminal[0].get('response_status')!=req['status']: finding.append(f'{op}:GATEWAY_APPLICATION_OUTCOME_CONFLICT')
            if terminal[0]['_when']>req['_when']: finding.append(f'{op}:APPLICATION_OUTCOME_AFTER_GATEWAY_COMPLETION')
        starts=[a for a in apps if a['event']=='payment_started']
        if len(starts)==1 and starts[0]['_when']>req['_when']:finding.append(f'{op}:START_AFTER_RESPONSE')
        acquired=[a for a in apps if a['event'] in ('pool_acquire_timeout','pool_acquire_succeeded')]
        if len(acquired)!=1: finding.append(f'{op}:POOL_ACQUISITION_EVENT_MISSING_OR_AMBIGUOUS')
        elif starts and acquired[0]['_when']<starts[0]['_when']: finding.append(f'{op}:POOL_EVENT_BEFORE_START')
        if acquired:
            p=acquired[0]
            if p['event']=='pool_acquire_timeout' and p.get('connection_acquired') is not False:finding.append(f'{op}:POOL_TIMEOUT_STATE_DISAGREEMENT')
            if p['event']=='pool_acquire_succeeded' and p.get('connection_acquired') is not True:finding.append(f'{op}:POOL_SUCCESS_STATE_DISAGREEMENT')
        poolstatus=acquired[0]['event'] if acquired else 'MISSING'
        print(f'payment {op} request={rid} gateway={req["status"]} pool_event={poolstatus} event_ids={req["event_id"]},'+','.join(a['event_id'] for a in apps))
    snapshots=sorted((x for x in rows if x['event']=='pool_snapshot'),key=lambda x:x['_when'])
    for snap in snapshots:
        print(f'pool_snapshot {snap["event_id"]} size={snap["configured_max"]} checked_out={snap["checked_out"]} idle={snap["idle"]} pending={snap["pending"]}')
        if snap['checked_out']+snap['idle']>snap['configured_max']:finding.append(f'{snap["event_id"]}:POOL_COUNTS_EXCEED_MAX')
    byconn=defaultdict(list)
    for x in rows:
        if x['event'] in ('connection_borrowed','risk_call_started','connection_returned'):
            byconn[x['connection_id']].append(x)
    for conn,events in sorted(byconn.items()):
        groups=Counter(e['event'] for e in events)
        if any(groups[k]!=1 for k in ('connection_borrowed','risk_call_started','connection_returned')):
            finding.append(f'{conn}:CONNECTION_LIFECYCLE_INCOMPLETE');continue
        e={x['event']:x for x in events}
        if len({x.get('operation_id') for x in events})!=1:finding.append(f'{conn}:HOLDER_OPERATION_DISAGREEMENT')
        instances={x.get('instance') for x in events if x.get('instance')}
        if len(instances)>1:finding.append(f'{conn}:HOLDER_INSTANCE_DISAGREEMENT')
        if not e['connection_borrowed']['_when']<=e['risk_call_started']['_when']<=e['connection_returned']['_when']:
            finding.append(f'{conn}:HOLDER_CHRONOLOGY_CONFLICT')
        if e['risk_call_started'].get('connection_still_borrowed') is not True:
            finding.append(f'{conn}:HOLD_DURING_RISK_NOT_REPORTED')
        rr=[x for x in rows if x['source']=='risk-service' and x.get('risk_request_id')==e['risk_call_started'].get('risk_request_id')]
        acc=[x for x in rr if x['event']=='risk_request_accepted'];done=[x for x in rr if x['event']=='risk_response_sent']
        if len(acc)!=1 or len(done)!=1:finding.append(f'{conn}:RISK_REQUEST_ASSOCIATION_INCOMPLETE')
        else:
            if acc[0].get('operation_id')!=e['risk_call_started']['operation_id'] or done[0].get('operation_id')!=e['risk_call_started']['operation_id']:
                finding.append(f'{conn}:RISK_OPERATION_DISAGREEMENT')
            if not e['risk_call_started']['_when']<=acc[0]['_when']<=done[0]['_when']<=e['connection_returned']['_when']:
                finding.append(f'{conn}:RISK_VS_HOLDER_CHRONOLOGY_CONFLICT')
            status=done[0]['status']
            if status>=500:finding.append(f'{conn}:RISK_SERVICE_5XX_REPORTED:{status}')
            elif status>=400:finding.append(f'{conn}:RISK_SERVICE_4XX_REPORTED:{status}')
            print(f'risk_outcome {conn} event={done[0]["event_id"]} status={status}')
        print(f'holder {conn} borrowed={e["connection_borrowed"]["event_id"]} risk={e["risk_call_started"]["event_id"]} returned={e["connection_returned"]["event_id"]}')
    # Snapshot comparison uses observed holder lower bounds, not an invented complete inventory.
    for snap in snapshots:
        observed=[]
        for conn,events in byconn.items():
            borrows=[e for e in events if e['event']=='connection_borrowed']
            returns=[e for e in events if e['event']=='connection_returned']
            if len(borrows)!=1 or len(returns)!=1:continue
            b,r=borrows[0],returns[0]
            if (b.get('instance')==snap['instance'] and b['_when']<=snap['_when']<r['_when']):
                observed.append(conn)
        if len(observed)>snap['checked_out']:
            finding.append(f'{snap["event_id"]}:POOL_OCCUPANCY_CONFLICT')
        print(f'pool_reconcile {snap["event_id"]} observed_holders={len(observed)} reported_checked_out={snap["checked_out"]} holder_coverage=PARTIAL')
    db=[x for x in rows if x['event']=='database_snapshot']
    for s in db:
        print(f'database_sample {s["event_id"]} sampled_backends={s["sampled_sessions"]} active={s["active_queries"]} idle={s["idle_sessions"]} scope={s["scope"]}')
    for p in (x for x in rows if x['event']=='connection_probe'):
        print(f'database_probe {p["event_id"]} outcome={p["outcome"]} scope={p["scope"]}')
        if p['outcome']!='success':finding.append(f'{p["event_id"]}:DATABASE_PROBE_{p["outcome"].upper()}_REPORTED')
    if not finding: finding=['no_contract_conflicts_in_supplied_fixture']
    print('raw_records='+str(len(rows))+' source_files='+str(len(FILES)))
    print('findings='+';'.join(sorted(set(finding))))
    print('tool_scope=SOURCE_RELATIONSHIP_AUDIT; global_root_cause=NOT_EVALUATED')
    return finding
if __name__=='__main__':
    try:inspect(sys.argv[1] if len(sys.argv)>1 else 'evidence')
    except ValueError as e:print('INVALID_SOURCE '+str(e),file=sys.stderr);sys.exit(2)
