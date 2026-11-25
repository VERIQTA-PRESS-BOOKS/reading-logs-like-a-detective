#!/usr/bin/env python3
"""Structural and contract-specific negative tests using disposable copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import copy,json,contextlib,io
from inspect_exchange import inspect
ROOT=Path(__file__).resolve().parent/'evidence'
def source():return {p.name:[json.loads(x) for x in p.read_text().splitlines()] for p in ROOT.glob('*.jsonl')}
def run(data):
    with TemporaryDirectory() as t:
        root=Path(t)
        for name,records in data.items():(root/name).write_text(''.join(json.dumps(x)+'\n' for x in records))
        with contextlib.redirect_stdout(io.StringIO()):return inspect(root)
def rejects(label,mutate):
    data=source();mutate(data)
    try:run(data)
    except ValueError:print(label+'=PASS');return
    raise AssertionError(f'{label}: accepted invalid evidence')
assert run(source())['records']==14
rejects('duplicate_send',lambda d:d['caller.jsonl'].insert(0,copy.deepcopy(d['caller.jsonl'][0])))
rejects('different_traceparent',lambda d:d['callee.jsonl'][0].update(traceparent='00-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa-bbbbbbbbbbbbbbbb-01'))
rejects('mismatched_operation',lambda d:d['callee.jsonl'][0].update(operation_id='other'))
rejects('timeout_duration',lambda d:d['caller.jsonl'][1].update(elapsed_ms=401))
rejects('bad_receiver_order',lambda d:d['callee.jsonl'][1].update(time='2026-10-14T14:22:00.001Z'))
rejects('duplicate_commit',lambda d:d['callee.jsonl'].append(copy.deepcopy(d['callee.jsonl'][1])))
rejects('same_key_separate_effect',lambda d:[x.update(idempotency_key='reserve-1901-A') for x in d['caller.jsonl']+d['callee.jsonl'] if x.get('attempt_id')=='att-2'])
rejects('wrong_response',lambda d:d['caller.jsonl'][4].update(reservation_id='res-other'))
rejects('missing_retry',lambda d:d['caller.jsonl'].pop(2))
rejects('missing_contract_fingerprint',lambda d:d['callee.jsonl'][0].update(request_fingerprint='reserve:OTHER'))
print('fixed_fixture=PASS negative_tests=10/10')
