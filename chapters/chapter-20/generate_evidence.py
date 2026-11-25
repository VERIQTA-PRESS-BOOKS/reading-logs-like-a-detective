#!/usr/bin/env python3
"""Create original, synthetic distributed logs; never overwrite evidence."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'evidence'
OP = 'op-2007'
ENV = 'prod'

def event(eid, service, event_name, seconds, ingest, *, operation=OP, **other):
    return {'event_id': eid, 'event_time': f'2026-10-14T09:15:{seconds}Z',
            'ingest_time': f'2026-10-14T{ingest}Z', 'service': service,
            'environment': ENV, 'operation_id': operation,
            'source_instance': {'gateway':'gateway-01','orders-api':'orders-02','inventory-service':'inventory-03','log-collector':'collector-01'}[service],
            'source_lifetime':'boot-vq20-01',
            'event': event_name, **other}

DATA = {
    'gateway.jsonl': [
        event('gw-1', 'gateway', 'request_received', '00.010', '09:15:01.010', status=None),
        event('gw-2', 'gateway', 'response_sent', '00.720', '09:15:01.720', status=503),
        event('gw-2', 'gateway', 'response_sent', '00.720', '09:15:03.120', status=503,
              collection_path='retry-copy'),
    ],
    'orders.jsonl': [
        event('ord-1', 'orders-api', 'request_started', '00.030', '09:15:01.030'),
        event('ord-2', 'orders-api', 'inventory_call_started', '00.130', '09:15:01.130'),
        event('ord-3', 'orders-api', 'inventory_call_timeout', '00.590', '09:19:10.000'),
        event('ord-4', 'orders-api', 'request_failed', '00.650', '09:19:10.100'),
    ],
    'inventory.jsonl': [
        event('inv-14', 'inventory-service', 'request_received', '00.170', '09:19:11.000',
              stream='inventory-primary', sequence=14),
        event('inv-16', 'inventory-service', 'admission_rejected', '00.310', '09:19:11.100',
              stream='inventory-primary', sequence=16, reason='capacity_policy'),
        event('inv-17', 'inventory-service', 'response_write_attempted', '00.410', '09:19:11.200',
              stream='inventory-primary', sequence=17, status=429),
        event('inv-18', 'inventory-service', 'unrelated_failure', '00.450', '09:15:02.450',
              operation='op-2019', stream='inventory-other', sequence=2),
    ],
    'collector.jsonl': [
        event('col-1', 'log-collector', 'buffer_opened', '00.200', '09:15:00.300',
              operation=None, component='inventory-forwarder'),
        event('col-2', 'log-collector', 'buffer_flushed', '00.900', '09:19:09.000',
              operation=None, component='inventory-forwarder'),
        event('col-3', 'log-collector', 'sequence_gap_observed', '00.950', '09:19:09.200',
              operation=None, stream='inventory-primary', expected_sequence=15,
              received_sequence=16),
    ],
}

# Collector-observed time: known for inventory, unknown for orders.
for r in DATA['inventory.jsonl'][:3]:
    r['observed_time']='2026-10-14T09:19:08.000Z'
# These collector management events occurred after the incident, not at 09:15.
DATA['collector.jsonl'][1]['event_time'] = '2026-10-14T09:19:09.000Z'
DATA['collector.jsonl'][1]['ingest_time'] = '2026-10-14T09:19:09.100Z'
DATA['collector.jsonl'][2]['event_time'] = '2026-10-14T09:19:11.150Z'
DATA['collector.jsonl'][2]['ingest_time'] = '2026-10-14T09:19:11.250Z'

def main():
    if OUT.exists():
        raise SystemExit('Refusing to overwrite original evidence')
    OUT.mkdir()
    for name, rows in DATA.items():
        with (OUT / name).open('w', encoding='utf-8') as stream:
            for row in rows:
                stream.write(json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n')
    print(f'files={len(DATA)} raw_records={sum(map(len, DATA.values()))}')

if __name__ == '__main__':
    main()
