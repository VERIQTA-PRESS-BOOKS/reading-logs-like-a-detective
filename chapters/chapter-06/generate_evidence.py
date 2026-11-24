#!/usr/bin/env python3
"""Generate deterministic synthetic JSONL evidence; no overwrite and no production data."""
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = datetime(2026, 10, 14, 14, 0, tzinfo=timezone.utc)

def stamp(milliseconds):
    return (BASE + timedelta(milliseconds=milliseconds)).isoformat(timespec='milliseconds').replace('+00:00', 'Z')

def emit(stream, milliseconds, service, level, request_id, event, **attributes):
    record = {'timestamp': stamp(milliseconds), 'service': service, 'level': level,
              'request_id': request_id, 'event': event}
    record.update(attributes)
    stream.write(json.dumps(record, separators=(',', ':')) + '\n')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--normal', type=int, default=60000)
    parser.add_argument('--output', type=Path, default=Path('evidence/events.jsonl'))
    args = parser.parse_args()
    if args.normal < 30002:
        parser.error('--normal must be at least 30002 to include the case study')
    if args.output.exists():
        parser.error('Refusing to overwrite existing evidence')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8') as output:
        for i in range(args.normal):
            service = ('orders-api', 'inventory-service', 'notification-worker')[i % 3]
            event = ('request_complete', 'inventory_checked', 'notification_processed')[i % 3]
            emit(output, i * 20, service, 'INFO', f'req-{100000+i}',
                 event, duration_ms=i % 37 + 8)
            if i == 30000:
                start = i * 20
                emit(output, start + 1, 'orders-api', 'INFO', 'req-8607',
                     'inventory_lookup_started', attempt=1)
                emit(output, start + 251, 'orders-api', 'ERROR', 'req-8607',
                     'inventory_timeout', deadline_ms=250, attempt=1)
                emit(output, start + 255, 'orders-api', 'WARN', 'req-8607',
                     'order_abandoned', attempt=1)
                emit(output, start + 421, 'inventory-service', 'INFO', 'req-8607',
                     'inventory_lookup_completed', duration_ms=420, attempt=1)
                emit(output, start + 430, 'orders-api', 'INFO', 'req-8607',
                     'investigator_note', note='Customer payload includes ERROR; this is not severity')
            if i == 30001:
                output.write('{"timestamp":"broken","event":\n')
    print(f'Normal: {args.normal} additional valid: 5, malformed: 1')
    print(f'Total physical lines: {args.normal+6}')

if __name__ == '__main__':
    main()
