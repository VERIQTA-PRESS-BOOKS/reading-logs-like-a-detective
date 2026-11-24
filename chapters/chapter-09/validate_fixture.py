#!/usr/bin/env python3
"""Regression test of the unmodified fixed synthetic teaching dataset."""
import contextlib, io
from pathlib import Path
from analyze_time import analyze,load

root=Path(__file__).resolve().parent/'evidence'
assert [len(load(root/name)) for name in ('nginx-access.jsonl','orders-api.jsonl','clock-comparison.jsonl')]==[3,4,4]
with contextlib.redirect_stdout(io.StringIO()) as output:
    order=analyze(root,'req-8917')
assert order=='APPLICATION_BEFORE_GATEWAY',output.getvalue()
assert 'offset_range_ms=[2100,2200]' in output.getvalue()
assert 'conditional_prepared_interval=16:08:20.850..16:08:20.950' in output.getvalue()
print('fixture_validation=PASS')
