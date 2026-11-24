#!/usr/bin/env python3
"""Produce synthetic evidence for the independent VQ-RLD-LAB-010 case."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
REQUEST = 'edge-1047'
CLIENT = 'client-key-reused'
OPERATION = 'inv-1047'
SOURCES = {
    'gateway-access.jsonl': [
        {'timestamp':'2026-10-14T11:05:00.000Z','environment':'prod','service':'nginx','source_kind':'nginx_access_normalized','event':'request_accepted','edge_request_id':REQUEST,'client_request_id':CLIENT,'route':'/orders/ord-624','connection_number':761},
        {'timestamp':'2026-10-14T11:05:00.090Z','environment':'prod','service':'nginx','source_kind':'nginx_access_normalized','event':'request_finished','edge_request_id':REQUEST,'client_request_id':CLIENT,'route':'/orders/ord-624','connection_number':761,'status':502,'upstream_addr':'127.0.0.1:8000','upstream_status':'502','upstream_response_time':'0.082','upstream_attempts':1,'attempt_result':'invalid_header'},
        {'timestamp':'2026-10-14T11:05:00.100Z','environment':'prod','service':'nginx','source_kind':'nginx_access_normalized','event':'request_accepted','edge_request_id':'edge-1048','client_request_id':CLIENT,'route':'/health','connection_number':762},
        {'timestamp':'2026-10-14T11:05:00.120Z','environment':'prod','service':'nginx','source_kind':'nginx_access_normalized','event':'request_finished','edge_request_id':'edge-1048','client_request_id':CLIENT,'route':'/health','connection_number':762,'status':200},
    ],
    'gateway-error.jsonl': [
        {'timestamp':'2026-10-14T11:05:00.082Z','environment':'prod','service':'nginx','source_kind':'nginx_error_normalized','event':'upstream_header_invalid','edge_request_id':REQUEST,'edge_request_id_provenance':'synthetic_enrichment_from_connection_and_route','connection_number':761,'route':'/orders/ord-624','upstream_addr':'127.0.0.1:8000','raw_message':'upstream sent invalid header while reading response header from upstream'},
        {'timestamp':'2026-10-14T11:05:00.072Z','environment':'prod','service':'nginx','source_kind':'nginx_error_normalized','event':'client_closed_connection','edge_request_id':'edge-unrelated','connection_number':999,'route':'/other','raw_message':'client prematurely closed connection'},
    ],
    'orders-api.jsonl': [
        {'timestamp':'2026-10-14T11:05:00.011Z','environment':'prod','service':'orders-api','event':'request_received','edge_request_id':REQUEST,'route':'/orders/ord-624'},
        {'timestamp':'2026-10-14T11:05:00.020Z','environment':'prod','service':'orders-api','event':'inventory_lookup_started','edge_request_id':REQUEST,'operation_id':OPERATION},
        {'timestamp':'2026-10-14T11:05:00.051Z','environment':'prod','service':'orders-api','event':'inventory_lookup_result','edge_request_id':REQUEST,'operation_id':OPERATION,'lookup_status':'found'},
        {'timestamp':'2026-10-14T11:05:00.063Z','environment':'prod','service':'orders-api','event':'response_prepared','edge_request_id':REQUEST,'prepared_http_status':200,'response_transmitted':None},
        {'timestamp':'2026-10-14T11:05:00.109Z','environment':'prod','service':'orders-api','event':'health_check_handled','edge_request_id':'edge-1048'},
    ],
    'inventory-service.jsonl': [
        {'timestamp':'2026-10-14T11:05:00.031Z','environment':'prod','service':'inventory-service','event':'lookup_received','operation_id':OPERATION,'order_id':'ord-624'},
        {'timestamp':'2026-10-14T11:05:00.046Z','environment':'prod','service':'inventory-service','event':'lookup_completed','operation_id':OPERATION,'order_id':'ord-624','result':'found'},
        {'timestamp':'2026-10-14T11:05:00.037Z','environment':'staging','service':'inventory-service','event':'lookup_failed','operation_id':OPERATION,'order_id':'ord-other'},
    ],
    'notification-worker.jsonl': [
        {'timestamp':'2026-10-14T11:05:00.070Z','environment':'prod','service':'notification-worker','level':'ERROR','event':'email_delivery_failed','job_id':'job-unrelated-33'},
        {'timestamp':'2026-10-14T11:05:00.104Z','environment':'prod','service':'notification-worker','level':'INFO','event':'retry_scheduled','job_id':'job-unrelated-33'},
    ],
    'postgres.jsonl': [
        {'timestamp':'2026-10-14T11:05:00.055Z','environment':'prod','service':'postgres','level':'WARNING','event':'connection_pool_warning','pool_id':'reporting-pool','order_id':'ord-unrelated'},
    ]
}
RAW = ('2026/10/14 11:05:00 [error] 12#12: *761 upstream sent invalid header '
       'while reading response header from upstream, client: 192.0.2.22, '
       'server: veriqta.example, request: "GET /orders/ord-624 HTTP/1.1", '
       'upstream: "http://127.0.0.1:8000/orders/ord-624", host: "veriqta.example"\n')

def main():
    if ROOT.exists():
        raise SystemExit('Evidence already exists; preserve it before regenerating')
    ROOT.mkdir(parents=True)
    for name, rows in SOURCES.items():
        with (ROOT/name).open('w', encoding='utf-8') as out:
            for row in rows:
                out.write(json.dumps(row, separators=(',', ':'))+'\n')
    (ROOT/'nginx-error-representative.log').write_text(RAW, encoding='utf-8')
    print(f'jsonl_files={len(SOURCES)} jsonl_records={sum(map(len,SOURCES.values()))}')
    print('representative_raw_error_lines=1')

if __name__ == '__main__':
    main()
