#!/usr/bin/env python3
"""Generate isolated synthetic incomplete-execution evidence; do not overwrite."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
REQUEST = 'req-8819'
OPERATION = 'reserve-8819'
SOURCES = {
    'gateway.jsonl': [
        {'timestamp':'2026-10-14T09:42:01.000Z','service':'nginx','event':'request_accepted','request_id':REQUEST,'path':'/orders'},
        {'timestamp':'2026-10-14T09:42:13.190Z','service':'nginx','event':'http_response_recorded','request_id':REQUEST,'status':504},
    ],
    'orders-api.jsonl': [
        {'timestamp':'2026-10-14T09:42:01.100Z','service':'orders-api','event':'order_received','request_id':REQUEST},
        {'timestamp':'2026-10-14T09:42:01.150Z','service':'orders-api','event':'inventory_reservation_initiated','request_id':REQUEST,'operation_id':OPERATION},
        {'timestamp':'2026-10-14T09:42:13.100Z','service':'orders-api','event':'request_abandoned','request_id':REQUEST,'reason':'deadline_exceeded'},
        {'timestamp':'2026-10-14T09:42:18.000Z','service':'orders-api','event':'health_check_ok','request_id':'health-42'},
    ],
    'inventory-service.jsonl': [
        {'timestamp':'2026-10-14T09:42:16.670Z','service':'inventory-service','event':'reservation_received','operation_id':OPERATION,'clock_domain':'inventory-host'},
        {'timestamp':'2026-10-14T09:42:17.120Z','service':'inventory-service','event':'reservation_completed','operation_id':OPERATION,'clock_domain':'inventory-host','elapsed_ms':450},
        {'timestamp':'2026-10-14T09:42:17.500Z','service':'clock-comparison-agent','event':'clock_offset_estimate','clock_domain':'inventory-host','reference':'orders-api-host','method':'synthetic_single_sample_clock_comparison','offset_ms':4000,'uncertainty_ms':100,'note':'illustrative; accuracy, stability and relevance not independently verified'},
        {'timestamp':'2026-10-14T09:42:18.000Z','service':'inventory-service','event':'stock_check','operation_id':'reserve-unrelated','clock_domain':'inventory-host'},
    ],
}

def main():
    if ROOT.exists():
        raise SystemExit('Evidence directory already exists; preserve original before regenerating')
    ROOT.mkdir(parents=True)
    for name,records in SOURCES.items():
        with (ROOT/name).open('w',encoding='utf-8') as output:
            for record in records:
                output.write(json.dumps(record,separators=(',',':'))+'\n')
    print(f'source_files={len(SOURCES)}')
    print(f'physical_records={sum(len(rows) for rows in SOURCES.values())}')

if __name__=='__main__':
    main()
