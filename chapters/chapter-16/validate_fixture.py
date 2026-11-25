#!/usr/bin/env python3
"""Separate fixture regression and six adversarial validations."""
import contextlib
import copy
import io
import json
import tempfile
from pathlib import Path
from inspect_lifecycle import analyze

ROOT=Path(__file__).resolve().parent/'evidence'
NAMES=('runtime.jsonl','application.jsonl','context.jsonl')
DATA={name:[json.loads(s) for s in (ROOT/name).read_text().splitlines()] for name in NAMES}

def evaluate(changes, should_fail=True):
    payload=copy.deepcopy(DATA)
    changes(payload)
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        for name,records in payload.items():
            (root/name).write_text(''.join(json.dumps(x)+'\n' for x in records))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            try:
                result=analyze(root)
            except ValueError:
                if not should_fail:
                    raise
                return 'rejected'
        if should_fail:
            raise AssertionError('expected rejection but analyzer accepted')
        assert len(result)==3
        assert 'selected_records=12' in out.getvalue()
        return 'accepted'

assert evaluate(lambda d:None,False)=='accepted'
cases={
 'duplicate_start':lambda d:d['runtime.jsonl'].insert(1,copy.deepcopy(d['runtime.jsonl'][0])),
 'die_without_start':lambda d:d['runtime.jsonl'].pop(0),
 'app_outside_attempt':lambda d:d['application.jsonl'][0].update(time='2026-10-14T10:16:14.000Z'),
 'unknown_action':lambda d:d['runtime.jsonl'][0].update(Action='teleport'),
 'malformed_exit':lambda d:d['runtime.jsonl'][1]['Actor']['Attributes'].update(exitCode='invalid'),
 'early_first_exit':lambda d:d['runtime.jsonl'][1].update(time='2026-10-14T10:16:00.400Z'),
 'unrecognized_application':lambda d:d['application.jsonl'][0].update(event='unexpected'),
}
for name,change in cases.items():
    assert evaluate(change)=='rejected',name
print(f'fixture=PASS negative_tests={len(cases)}')
