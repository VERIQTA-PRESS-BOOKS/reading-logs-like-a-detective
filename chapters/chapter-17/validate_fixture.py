#!/usr/bin/env python3
"""Fixed-fixture regression and negative source-integrity tests."""
import copy
import json
import tempfile
from pathlib import Path
from inspect_pod_evidence import analyze, EvidenceError

BASE=Path(__file__).resolve().parent/'evidence'
UID='a1111111-2222-4333-8444-555555555555'


def snapshot():
    return {p.name:[json.loads(l) for l in p.read_text().splitlines()] for p in BASE.glob('*.jsonl')}


def run(data, should_fail=False):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        for name,rows in data.items():
            (p/name).write_text(''.join(json.dumps(r)+'\n' for r in rows))
        try:
            result=analyze(p,UID)
            if should_fail: raise AssertionError('bad fixture was accepted')
            return result
        except EvidenceError:
            if not should_fail: raise

base=snapshot()
assert run(copy.deepcopy(base))['port']==9090
negative=[]

def test(label,mutate):
    x=copy.deepcopy(base); mutate(x); run(x,True); negative.append(label)

test('probe URL/spec mismatch', lambda x:x['kubelet-observations.jsonl'][0].update(endpoint='http://10.20.0.24:8080/health/live'))
test('killing precedes probe', lambda x:x['kubelet-observations.jsonl'][3].update(time='2026-10-14T10:14:02.000Z'))
test('container identity collision', lambda x:x['application.jsonl'][2].update(container_id='containerd://wrong'))
test('missing probe', lambda x:x['kubelet-observations.jsonl'].pop(1))
test('counter invalid', lambda x:x['pod-status.jsonl'][0].update(restart_count='3'))
test('aggregated event contradiction', lambda x:x['api-events.jsonl'][0].update(count=10))
test('shutdown after finished', lambda x:x['application.jsonl'][3].update(time='2026-10-14T10:14:19.000Z'))
test('startup probe without gating history', lambda x:x['pod-spec.jsonl'][0].update(startup_probe_configured=True))
test('invalid source kind',lambda x:x['pod-status.jsonl'][0].update(kind='killing'))
print(f'fixture=PASS negative_tests={len(negative)}/{len(negative)}')
