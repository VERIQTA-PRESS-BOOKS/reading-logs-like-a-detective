#!/usr/bin/env python3
"""Fixed-case regression; kept separate from the general-purpose analyzer."""
import contextlib,io
from pathlib import Path
from inspect_os_evidence import inspect,read
root=Path(__file__).resolve().parent/'evidence'
assert [len([r for r in read(root) if r[0]==f]) for f in ('kernel.jsonl','manager.jsonl','application.jsonl','gateway.jsonl','cgroup-snapshots.jsonl','context.jsonl')]==[3,3,2,1,3,2]
with contextlib.redirect_stdout(io.StringIO()) as f: n=inspect(root)
assert n==13
assert 'oom_kill_delta=1' in f.getvalue()
assert 'memory_growth_mechanism=UNDETERMINED' in f.getvalue()
print('fixture_validation=PASS')
