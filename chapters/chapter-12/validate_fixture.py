#!/usr/bin/env python3
"""Fixture assertions and negative source-integrity tests (local only)."""
import contextlib, io, json, tempfile, shutil
from pathlib import Path
from inspect_chain import analyze

root=Path(__file__).resolve().parent/'evidence'/'guided'
with contextlib.redirect_stdout(io.StringIO()) as output:
    matched=analyze(root,'req-1212')
assert len(matched)==10
assert sum(x[2]['level']=='ERROR' for x in matched)==1
assert 'earliest_recorded_error_by_timestamp=delivery_failed' in output.getvalue()
assert all(x[2]['environment']=='prod' for x in matched)

with tempfile.TemporaryDirectory() as td:
    work=Path(td)
    for file in root.glob('*.jsonl'):shutil.copy2(file,work/file.name)
    path=work/'inventory-service.jsonl'
    with path.open('a') as stream:
        stream.write(json.dumps({'timestamp':'2026-10-14T12:00:00.280Z','environment':'prod','service':'inventory-service','level':'INFO','event':'collision','operation_id':'reserve-1212','request_id':'another-request'})+'\n')
    try:analyze(work,'req-1212');raise AssertionError('Missing collision rejection')
    except ValueError as exc:assert 'Ambiguous' in str(exc)
    path.write_text('malformed-json\n')
    try:analyze(work,'req-1212');raise AssertionError('Missing JSON rejection')
    except ValueError as exc:assert 'invalid JSON' in str(exc)
print('fixture_validation=PASS')
