#!/usr/bin/env python3
"""Fixed synthetic fixture regression, separate from analyzer behavior."""
import contextlib, io, json, tempfile
from pathlib import Path
from inspect_startup import analyze
from generate_evidence import POLICY
ROOT=Path(__file__).resolve().parent/'evidence'
assert POLICY['StartLimitBurst']==2 and POLICY['RestartSec_ms']==5000
with contextlib.redirect_stdout(io.StringIO()) as output:
    rows=analyze(ROOT)
assert len(rows)==13
assert 'executed_processes=2' in output.getvalue()
assert 'refused_start_requests=1' in output.getvalue()

def rejection(mutator,label):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);original={n:[json.loads(x) for x in (ROOT/n).read_text().splitlines()] for n in ('startup.jsonl','context.jsonl')}
        mutator(original)
        for n,rs in original.items():(p/n).write_text(''.join(json.dumps(x)+'\n' for x in rs))
        try:
            with contextlib.redirect_stdout(io.StringIO()):analyze(p)
        except ValueError:print(f'negative_{label}=PASS');return
        raise AssertionError('Expected rejection: '+label)
rejection(lambda d:d['startup.jsonl'][4].update(pid=9999),'unmatched_exit')
rejection(lambda d:d['startup.jsonl'][8].update(_SYSTEMD_INVOCATION_ID='other'),'conflicting_invocation')
rejection(lambda d:d['startup.jsonl'][6].update(timestamp='2026-10-14T09:16:00.460Z'),'restart_too_early')
rejection(lambda d:d['startup.jsonl'][12].update(attempt=4),'wrong_refusal_attempt')
rejection(lambda d:d['startup.jsonl'][0].update(_BOOT_ID='other-boot'),'multiple_boots')
print('fixture_validation=PASS')
