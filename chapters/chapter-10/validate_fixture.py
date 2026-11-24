#!/usr/bin/env python3
"""Test the fixed fixture and negative ambiguity/malformed-input cases."""
import contextlib
import io
import json
import tempfile
from pathlib import Path
from follow_request import follow, AmbiguousJoin, FILES

ROOT=Path(__file__).resolve().parent/'evidence'
with contextlib.redirect_stdout(io.StringIO()) as output:
    journey=follow(ROOT,'edge-1047')
assert len(journey)==9, len(journey)
assert len({(r['_source'],r['_line']) for r in journey})==9
assert sum(r['event']=='request_finished' for r in journey)==1
assert any(r.get('status')==502 for r in journey)
assert not any(r['service'] in ('postgres','notification-worker') for r in journey)
assert 'cross_environment_operation_collisions=1' in output.getvalue()

with tempfile.TemporaryDirectory() as temp:
    base=Path(temp)
    for file in FILES:
        (base/file).write_bytes((ROOT/file).read_bytes())
    with (base/'inventory-service.jsonl').open('a') as stream:
        stream.write(json.dumps({'timestamp':'2026-10-14T11:05:00.040Z','environment':'prod','service':'inventory-service','event':'lookup_received','operation_id':'inv-1047','edge_request_id':'edge-inconsistent'})+'\n')
    try:
        with contextlib.redirect_stdout(io.StringIO()): follow(base,'edge-1047')
    except AmbiguousJoin:
        pass
    else:
        raise AssertionError('Expected same-environment ambiguous parent rejection')
    (base/'inventory-service.jsonl').write_text('{bad json}\n')
    try:
        with contextlib.redirect_stdout(io.StringIO()): follow(base,'edge-1047')
    except ValueError:
        pass
    else:
        raise AssertionError('Expected malformed JSON rejection')
print('fixture_validation=PASS')
print('negative_ambiguity_test=PASS')
print('negative_malformed_json_test=PASS')
