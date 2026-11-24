#!/usr/bin/env python3
"""Validate every physical JSONL line, with explicit malformed locations."""
import json
import sys
from pathlib import Path

def main(path):
    valid = 0
    bad = []
    with Path(path).open(encoding='utf-8') as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError('expected JSON object')
                valid += 1
            except (json.JSONDecodeError, ValueError) as exc:
                bad.append((line_number, type(exc).__name__))
    print(f'valid_records={valid} malformed_records={len(bad)}')
    for line_number, category in bad[:10]:
        print(f'line={line_number} error={category}')
    return 1 if bad else 0

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 validate_jsonl.py FILE')
    raise SystemExit(main(sys.argv[1]))
