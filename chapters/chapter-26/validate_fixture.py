#!/usr/bin/env python3
"""Negative invalid-input and valid contradiction regressions."""
import contextlib,io,json,shutil,tempfile
from pathlib import Path
from investigate import inspect,load
ROOT=Path(__file__).resolve().parent/'evidence'

def copy():
    d=Path(tempfile.mkdtemp());shutil.copytree(ROOT,d/'evidence');return d

def mutate(name,event_id,fn):
    base=copy();path=base/'evidence'/name;arr=[json.loads(x) for x in path.read_text().splitlines()]
    for x in arr:
        if x['event_id']==event_id:fn(x)
    path.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in arr))
    return base

def run(p):
    with contextlib.redirect_stdout(io.StringIO()) as f:
        output=inspect(p/'evidence')
    return '\n'.join(output),f.getvalue()
invalid=[
 ('gateway.jsonl','gw-2601',lambda e:e.update(status='503')),
 ('gateway.jsonl','gw-2601',lambda e:e.update(event_id='gw-2602')),
 ('pool.jsonl','pool-2601',lambda e:e.update(checked_out=-1)),
 ('database.jsonl','db-2601',lambda e:e.update(time='2026-10-14Tnot-a-timeZ')),
 ('risk.jsonl','risk-ev-2601',lambda e:e.update(environment='stage')),
 ('gateway.jsonl','gw-2601',lambda e:e.update(source='payment-api')),
 ('database.jsonl','db-2601',lambda e:e.update(sampled_sessions=-1)),
 ('database.jsonl','db-2601',lambda e:e.update(active_queries=4)),
 ('risk.jsonl','risk-ev-2605',lambda e:e.pop('status')),
 ('risk.jsonl','risk-ev-2605',lambda e:e.update(status='500')),
 ('checkout.jsonl','hold-2605',lambda e:e.pop('risk_request_id')),
 ('risk.jsonl','risk-ev-2601',lambda e:e.update(event='unknown_event'))]
valid=[
 ('gateway.jsonl','gw-2601',lambda e:e.update(status=201),'GATEWAY_APPLICATION_OUTCOME_CONFLICT'),
 ('application.jsonl','app-2602',lambda e:e.update(connection_acquired=True),'POOL_TIMEOUT_STATE_DISAGREEMENT'),
 ('application.jsonl','app-2601',lambda e:e.update(request_id='different'),'INCOMPLETE_APPLICATION_LIFECYCLE'),
 ('checkout.jsonl','hold-2601',lambda e:e.update(operation_id='other'),'HOLDER_OPERATION_DISAGREEMENT'),
 ('checkout.jsonl','hold-2605',lambda e:e.update(connection_still_borrowed=False),'HOLD_DURING_RISK_NOT_REPORTED'),
 ('checkout.jsonl','hold-2609',lambda e:e.update(time='2026-10-14T14:06:08.000Z'),'HOLDER_CHRONOLOGY_CONFLICT'),
 ('risk.jsonl','risk-ev-2605',lambda e:e.update(operation_id='other'),'RISK_OPERATION_DISAGREEMENT'),
 ('pool.jsonl','pool-2601',lambda e:e.update(checked_out=5),'POOL_COUNTS_EXCEED_MAX'),
 ('risk.jsonl','risk-ev-2601',lambda e:e.update(risk_request_id='missing'),'RISK_REQUEST_ASSOCIATION_INCOMPLETE'),
 ('database.jsonl','db-2602',lambda e:e.update(outcome='failure'),'DATABASE_PROBE_FAILURE_REPORTED'),
 ('risk.jsonl','risk-ev-2605',lambda e:e.update(status=500),'RISK_SERVICE_5XX_REPORTED:500'),
 ('risk.jsonl','risk-ev-2606',lambda e:e.update(status=503),'RISK_SERVICE_5XX_REPORTED:503'),
 ('pool.jsonl','pool-2601',lambda e:e.update(checked_out=3),'POOL_OCCUPANCY_CONFLICT'),
 ('checkout.jsonl','hold-2601',lambda e:e.update(instance='payments-api-3'),None),
 ('checkout.jsonl','hold-2609',lambda e:e.update(instance='payments-api-3'),'HOLDER_INSTANCE_DISAGREEMENT'),
 ('database.jsonl','db-2602',lambda e:e.update(outcome='timeout'),'DATABASE_PROBE_TIMEOUT_REPORTED'),
 ('risk.jsonl','risk-ev-2605',lambda e:e.update(status=403),'RISK_SERVICE_4XX_REPORTED:403')]
if __name__=='__main__':
    base=copy(); findings,_=run(base);assert findings=='no_contract_conflicts_in_supplied_fixture';shutil.rmtree(base)
    print('baseline=PASS')
    for name,eid,change in invalid:
        d=mutate(name,eid,change)
        try:
            load(d/'evidence');raise AssertionError(f'accepted malformed {name}/{eid}')
        except ValueError:pass
        finally:shutil.rmtree(d)
    print(f'invalid_source_tests={len(invalid)}/{len(invalid)}')
    for name,eid,change,expected in valid:
        d=mutate(name,eid,change)
        try:
            ff,out=run(d)
            if expected: assert expected in ff,(expected,ff)
            else:assert 'holder_coverage=PARTIAL' in out
        finally:shutil.rmtree(d)
    print(f'valid_variation_tests={len(valid)}/{len(valid)}')
