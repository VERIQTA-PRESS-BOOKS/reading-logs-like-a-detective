#!/usr/bin/env python3
"""Fixed fixture regression checks and negative tests; distinct from general analysis."""
import contextlib
import io
import json
import shutil
import tempfile
from pathlib import Path
from analyze_patterns import summarize

root=Path(__file__).resolve().parent/'evidence'
with contextlib.redirect_stdout(io.StringIO()) as stream:
    totals,failed,worker,delivered=summarize(root)
assert sum(totals.values())==200
assert [sum(failed[w,r] for r in ('standard','priority')) for w in ('baseline','current')]==[12,20]
assert [worker[w] for w in ('baseline','current')]==[8,24]
assert sum(delivered.values())==4 and len(delivered)==2
assert 'baseline/ALL failures=12 requests=100 rate=12.0%' in stream.getvalue()
assert 'current/ALL failures=20 requests=100 rate=20.0%' in stream.getvalue()

def rejected(mutate, expected):
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        for name in ('gateway.jsonl','notification-worker.jsonl','collector-deliveries.jsonl'):
            shutil.copy2(root/name,directory/name)
        mutate(directory)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                summarize(directory)
        except ValueError as err:
            assert expected in str(err),(expected,str(err))
        else:
            raise AssertionError('Invalid fixture was accepted')

def alter_first(directory, change):
    path=directory/'gateway.jsonl'; lines=path.read_text().splitlines()
    row=json.loads(lines[0]);change(row)
    lines[0]=json.dumps(row)
    path.write_text('\n'.join(lines)+'\n')

rejected(lambda d:alter_first(d,lambda r:r.update(window='current')),'time/window')
rejected(lambda d:alter_first(d,lambda r:r.update(schema_version=2)),'schema version')
rejected(lambda d:alter_first(d,lambda r:r.update(service='orders-api')),'source')
rejected(lambda d:alter_first(d,lambda r:r.update(request_id='req-baseline-standard-001')),'Duplicate')
rejected(lambda d:alter_first(d,lambda r:r.update(timestamp='not-a-date')),'timestamp')
rejected(lambda d:(d/'gateway.jsonl').write_text('{bad json}\n'),'invalid JSON')
print('fixture_validation=PASS')
print('negative_tests=6')
