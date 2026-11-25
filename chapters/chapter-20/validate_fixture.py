#!/usr/bin/env python3
"""Positive and negative tests in disposable working directories."""
import contextlib,copy,io,json,tempfile
from pathlib import Path
from inspect_collection import SOURCES,analyze,load,search,dedup,gaps
ROOT=Path(__file__).resolve().parent/'evidence'
def fixture():return {name:[json.loads(s) for s in (ROOT/name).read_text().splitlines()] for name in SOURCES}
def invoke(data):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        for name,records in data.items():
            (p/name).write_text(''.join(json.dumps(r)+'\n' for r in records))
        with contextlib.redirect_stdout(io.StringIO()):return analyze(p)
def reject(name,mutate):
    data=fixture();mutate(data)
    try:invoke(data)
    except ValueError: print(name+'=REJECTED');return
    raise AssertionError(name+' accepted invalid source')
a=invoke(fixture());assert (a['raw'],a['selected'],a['unique'],a['early'],a['late'],a['dups'])==(14,10,9,4,5,1)
assert search(load(ROOT),operation='op-2007',environment='prod',limit=3)['truncated']
assert search(load(ROOT),operation='op-2007',environment='prod',limit=3)['returned']==3
assert len(search(load(ROOT),operation='op-2007',environment='prod',limit=20)['rows'])==10
assert len(search(load(ROOT),service='orders-api',operation='op-2007',ingest_end='2026-10-14T09:16:00Z')['rows'])==2
reject('conflicting_duplicate',lambda d:d['gateway.jsonl'][2].update(status=200))
reject('wrong_source',lambda d:d['orders.jsonl'][0].update(service='inventory-service'))
reject('invalid_clock',lambda d:d['orders.jsonl'][0].update(ingest_time='2026-10-14T09:14:00Z'))
reject('observation_after_ingest',lambda d:d['inventory.jsonl'][0].update(observed_time='2026-10-14T09:30:00Z'))
reject('malformed_sequence',lambda d:d['inventory.jsonl'][1].update(sequence='sixteen'))
reject('unverified_gap',lambda d:d['collector.jsonl'][2].update(expected_sequence=88))
reject('duplicate_event_id_wrong_instance',lambda d:d['gateway.jsonl'][2].update(source_instance='gateway-02')) if False else None
reject('missing_source_instance',lambda d:d['orders.jsonl'][0].pop('source_instance'))
reject('wrong_source_lifetime',lambda d:d['inventory.jsonl'][0].update(source_lifetime='new-boot'))
reject('bad_stream',lambda d:d['inventory.jsonl'][0].pop('stream'))
reject('duplicate_source_conflict',lambda d:d['gateway.jsonl'][2].update(event='request_received'))
# A second source instance with the same event ID is distinct and is not discarded.
data=fixture();clone=copy.deepcopy(data['gateway.jsonl'][1]);clone['source_instance']='gateway-02';data['gateway.jsonl'].append(clone)
assert invoke(data)['unique']==10
# Identical text under different event IDs is not a duplicate.
data=fixture();clone=copy.deepcopy(data['gateway.jsonl'][1]);clone['event_id']='gw-3';data['gateway.jsonl'].append(clone)
assert invoke(data)['unique']==10
print('fixture=PASS negative_tests=10/10 query_tests=4/4 identity_tests=2/2')
