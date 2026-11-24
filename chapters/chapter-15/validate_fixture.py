#!/usr/bin/env python3
"""Regression and negative tests on disposable copies of Chapter 15 evidence."""
import json,tempfile,shutil
from pathlib import Path
from inspect_gateway import analyze
SOURCE=Path(__file__).resolve().parent/'evidence'
expected={'gw-1501':'connection_refused_supported','gw-1502':'header_incomplete_supported','gw-1503':'upstream_origin_supported','gw-1504':'recorded_success'}
assert analyze(SOURCE,quiet=True)[0]==expected
cases=[('duplicate_id','gateway-access.jsonl',lambda rows: rows.append(dict(rows[0]))),('bad_status','gateway-access.jsonl',lambda rows:rows[0].update(status='9999')),('bad_timing','gateway-access.jsonl',lambda rows:rows[0].update(upstream_connect_time='zero')),('orphan_app','application.jsonl',lambda rows:rows[0].update(gateway_id='unknown')),('malformed_request','gateway-access.jsonl',lambda rows:rows[0].update(request='BROKEN')),('multi_attempt','gateway-access.jsonl',lambda rows:rows[0].update(upstream_addr='10.20.0.12:8080, 10.20.0.11:8080'))]
for name,filename,mutate in cases:
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)
        for source in SOURCE.glob('*.jsonl'): shutil.copy2(source,dest/source.name)
        path=dest/filename;rows=[json.loads(x) for x in path.read_text().splitlines()];mutate(rows)
        path.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
        try: analyze(dest,quiet=True)
        except ValueError: pass
        else: raise AssertionError('Expected rejection: '+name)
# An unmatched, valid error is an unresolved association, not a forced match.
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)
    for source in SOURCE.glob('*.jsonl'): shutil.copy2(source,dest/source.name)
    path=dest/'gateway-errors.jsonl'
    rows=[json.loads(x) for x in path.read_text().splitlines()]
    rows[0]['upstream_addr']='10.20.0.11:8080'
    path.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
    classified,_=analyze(dest,quiet=True)
    assert classified['gw-1501']=='origin_unresolved'
print(f'fixture=PASS negative_tests={len(cases)} unmatched_association=UNRESOLVED')
