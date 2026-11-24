#!/usr/bin/env python3
"""Count valid records by (service,event); report invalid lines separately."""
import collections
import json
import sys
from pathlib import Path

def main(path):
    counts = collections.Counter()
    unique = set()
    bad = []
    for number, line in enumerate(Path(path).open(encoding='utf-8'), 1):
        try:
            record = json.loads(line)
            if not isinstance(record, dict):
                raise ValueError('non-object')
        except (json.JSONDecodeError, ValueError):
            bad.append(number)
            continue
        counts[record.get('service'), record.get('event')] += 1
        if record.get('request_id') is not None:
            unique.add(record['request_id'])
    print('valid_records', sum(counts.values()))
    print('unique_request_ids', len(unique))
    print('malformed_lines', len(bad))
    for (service,event),count in sorted(counts.items()):
        print(service, event, count, sep='\t')
    return 1 if bad else 0

if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python3 aggregate_events.py FILE')
    raise SystemExit(main(sys.argv[1]))
