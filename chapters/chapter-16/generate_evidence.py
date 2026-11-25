#!/usr/bin/env python3
"""Generate deterministic, non-overwriting, synthetic Docker-like evidence."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
CID = 'a16f0d3b77c2'
BOOT = 'boot-vq-16'

def ts(s):
    return datetime.fromisoformat('2026-10-14T' + s + '+00:00').isoformat().replace('+00:00', 'Z')

def engine(s, action, **attrs):
    return {'time': ts(s), 'Type': 'container', 'Action': action,
            'Actor': {'ID': CID, 'Attributes': {'name': 'veriqta-orders-api', **attrs}},
            'scope': {'boot': BOOT, 'environment': 'lab'}}

def app(s, event, **fields):
    return {'time': ts(s), 'stream': 'stderr' if event == 'config_rejected' else 'stdout',
            'container_id': CID, 'boot': BOOT, 'environment': 'lab',
            'event': event, 'revision': 'cfg-16', **fields}

DATA = {
    'runtime.jsonl': [
        engine('10:16:00.010', 'start', pid='6101'),
        engine('10:16:12.420', 'die', exitCode='78', oomKilled='false'),
        engine('10:16:15.050', 'start', pid='6118'),
        engine('10:16:27.410', 'die', exitCode='78', oomKilled='false'),
        engine('10:16:30.040', 'start', pid='6144'),
        engine('10:16:42.390', 'die', exitCode='78', oomKilled='false'),
    ],
    'application.jsonl': [
        app('10:16:10.080', 'config_loaded'),
        app('10:16:12.300', 'config_rejected', key='ORDERS_QUEUE_CAPACITY', value='unlimited', expected='positive_integer'),
        app('10:16:25.120', 'config_loaded'),
        app('10:16:27.290', 'config_rejected', key='ORDERS_QUEUE_CAPACITY', value='unlimited', expected='positive_integer'),
        app('10:16:40.120', 'config_loaded'),
        app('10:16:42.270', 'config_rejected', key='ORDERS_QUEUE_CAPACITY', value='unlimited', expected='positive_integer'),
    ],
    'context.jsonl': [
        {'time': ts('10:16:26.000'), 'Type': 'container', 'Action': 'die', 'Actor': {'ID': 'other-container', 'Attributes': {'exitCode': '137', 'oomKilled': 'true'}}, 'scope': {'boot': BOOT, 'environment': 'lab'}},
        {'time': ts('10:16:41.000'), 'stream': 'stderr', 'container_id': CID, 'boot': BOOT, 'environment': 'staging', 'event': 'config_rejected', 'revision': 'cfg-test', 'key': 'DATABASE_HOST', 'value': 'bad', 'expected': 'hostname'},
    ],
}

def main():
    if ROOT.exists():
        raise SystemExit('evidence directory exists; preserve original sources before rerunning')
    ROOT.mkdir()
    for name, records in DATA.items():
        with (ROOT/name).open('w', encoding='utf-8') as file:
            for r in records:
                file.write(json.dumps(r, separators=(',', ':'), sort_keys=True)+'\n')
    print(f'files={len(DATA)} records={sum(map(len, DATA.values()))}')

if __name__ == '__main__':
    main()
