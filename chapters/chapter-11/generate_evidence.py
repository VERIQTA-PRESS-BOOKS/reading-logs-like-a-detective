#!/usr/bin/env python3
"""Generate original, synthetic VERIQTA log extracts without overwriting evidence."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
BASE = datetime(2026, 10, 14, 9, 0, tzinfo=timezone.utc)
COHORTS = {
    'baseline': {'standard': (90, 9), 'priority': (10, 3)},
    'current': {'standard': (50, 5), 'priority': (50, 15)},
}
WORKER_COUNTS = {'baseline': 8, 'current': 24}

def iso(t):
    return t.isoformat(timespec='milliseconds').replace('+00:00', 'Z')

def write(out, item):
    out.write(json.dumps(item, separators=(',', ':'), sort_keys=True) + '\n')

def main():
    if ROOT.exists():
        raise SystemExit('Original evidence already exists: preserve before regenerating')
    ROOT.mkdir(parents=True)
    selected = []
    with (ROOT / 'gateway.jsonl').open('w', encoding='utf-8') as gw:
        for w_index, (window, groups) in enumerate(COHORTS.items()):
            start = BASE + timedelta(hours=w_index)
            for route, (volume, failed) in groups.items():
                for idx in range(volume):
                    # Spread each route cohort over the full observation hour.
                    at = start + timedelta(seconds=(idx + .5) * 3600 / volume)
                    event_id = f'gw-{window}-{route}-{idx:03d}'
                    rec = {'timestamp': iso(at), 'service': 'nginx', 'environment': 'prod',
                           'schema_version': 1, 'event': 'request_finished',
                           'event_id': event_id, 'request_id': f'req-{window}-{route}-{idx:03d}',
                           'window': window, 'route_class': route,
                           'status': 503 if idx < failed else 200}
                    write(gw, rec)
                    if idx == 0 and route == 'priority':
                        selected.append(rec)
    with (ROOT / 'notification-worker.jsonl').open('w', encoding='utf-8') as worker:
        for w_index, (window, count) in enumerate(WORKER_COUNTS.items()):
            start = BASE + timedelta(hours=w_index)
            for idx in range(count):
                at = start + timedelta(seconds=(idx + .5) * 3600 / count)
                write(worker, {'timestamp': iso(at), 'service':'notification-worker',
                               'environment':'prod','schema_version':1,'event':'retry_failed',
                               'window':window,'level':'ERROR', 'job_id':f'job-{window}-{idx:03d}'})
    with (ROOT / 'collector-deliveries.jsonl').open('w', encoding='utf-8') as collector:
        for i,source in enumerate(selected):
            # Duplicated delivery; not a second original HTTP request.
            for attempt in (1,2):
                at = BASE + timedelta(hours=2,minutes=1,seconds=i*10+attempt)
                write(collector, {'observed_timestamp':iso(at), 'service':'log-collector',
                                  'environment':'prod','schema_version':1,
                                  'event':'delivery_observed', 'source_event_id':source['event_id'],
                                  'delivery_attempt':attempt,
                                  'source_timestamp':source['timestamp']})
    print('original_gateway_records=200')
    print('worker_retry_records=32')
    print('collector_delivery_records=4')
    print('physical_records=236')

if __name__ == '__main__':
    main()
