#!/usr/bin/env python3
"""Regression tests mutate disposable copies, never source evidence."""
import contextlib, copy, io, json, tempfile
from pathlib import Path
from inspect_evidence import inspect, SCHEMA
BASE=Path(__file__).resolve().parent/'evidence'
def get():return {name:[json.loads(t) for t in (BASE/name).read_text().splitlines()] for name in SCHEMA}
def run(data):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        for name,rows in data.items(): (p/name).write_text(''.join(json.dumps(x)+'\n' for x in rows))
        with contextlib.redirect_stdout(io.StringIO()):return inspect(p)
def reject(name,alter):
    data=get();alter(data)
    try:run(data)
    except ValueError:print(name+'=PASS');return
    raise AssertionError(name+' unexpectedly accepted')
assert run(get())==4210
print('fixed_fixture=PASS')
reject('duration_mismatch',lambda d:d['app.jsonl'][-1].update(wait_ms=999))
reject('duplicate_snapshot',lambda d:d['pool.jsonl'].append(copy.deepcopy(d['pool.jsonl'][0])))
reject('released_handle',lambda d:d['pool.jsonl'][0].update(occupied_handles=['conn-a']))
reject('wrong_pool_pending',lambda d:d['pool.jsonl'][0].update(pending_ids=['unrelated']))
reject('waiter_session_mismatch',lambda d:d['pg-blockers.jsonl'][0].update(session_id='other-session'))
reject('conflicting_blockers',lambda d:d['pg-blockers.jsonl'][0].update(blocked_by=[9999]))
reject('duplicate_backend',lambda d:d['pg-activity.jsonl'].append(copy.deepcopy(d['pg-activity.jsonl'][1])))
reject('reversed_log_timing',lambda d:d['postgres-server.jsonl'][0].update(time='2026-10-14T09:41:05.100Z'))
reject('unsupported_event',lambda d:d['pg-activity.jsonl'][0].update(event='mystery'))
reject('backend_lifetime_mismatch',lambda d:d['app.jsonl'][0].update(backend_start='2026-10-14T09:29:00Z'))
print('negative_tests=10/10')
