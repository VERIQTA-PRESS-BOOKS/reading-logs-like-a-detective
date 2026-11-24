#!/usr/bin/env python3
"""Generate fixed, explicitly synthetic Chapter 15 gateway evidence."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent / "evidence"

ACCESS = [
 dict(time="2026-10-14T10:42:18.100Z",request_id="gw-1501",connection="8101",request="GET /api/orders/42 HTTP/1.1",status="502",request_time="0.003",upstream_addr="10.20.0.12:8080",upstream_status="502",upstream_connect_time="-",upstream_header_time="-",upstream_response_time="0.001"),
 dict(time="2026-10-14T10:42:19.200Z",request_id="gw-1502",connection="8102",request="GET /api/orders/43 HTTP/1.1",status="502",request_time="0.019",upstream_addr="10.20.0.11:8080",upstream_status="502",upstream_connect_time="0.001",upstream_header_time="-",upstream_response_time="0.016"),
 dict(time="2026-10-14T10:42:20.300Z",request_id="gw-1503",connection="8103",request="GET /api/orders/44 HTTP/1.1",status="502",request_time="0.015",upstream_addr="10.20.0.11:8080",upstream_status="502",upstream_connect_time="0.001",upstream_header_time="0.011",upstream_response_time="0.011"),
 dict(time="2026-10-14T10:42:21.400Z",request_id="gw-1504",connection="8104",request="GET /api/orders/45 HTTP/1.1",status="200",request_time="0.014",upstream_addr="10.20.0.11:8080",upstream_status="200",upstream_connect_time="0.001",upstream_header_time="0.009",upstream_response_time="0.010"),
]
# These are normalized extracts of representative NGINX error text. No fabricated request_id joins.
ERRORS = [
 dict(time="2026-10-14T10:42:18.099Z",source="nginx-error",connection="8101",request="GET /api/orders/42 HTTP/1.1",upstream_addr="10.20.0.12:8080",event="connect_refused",message="connect() failed (111: Connection refused) while connecting to upstream"),
 dict(time="2026-10-14T10:42:19.199Z",source="nginx-error",connection="8102",request="GET /api/orders/43 HTTP/1.1",upstream_addr="10.20.0.11:8080",event="header_incomplete",message="upstream prematurely closed connection while reading response header from upstream"),
]
APP = [
 dict(time="2026-10-14T10:42:19.180Z",source="orders-api",gateway_id="gw-1502",upstream_addr="10.20.0.11:8080",event="request_received"),
 dict(time="2026-10-14T10:42:20.290Z",source="orders-api",gateway_id="gw-1503",upstream_addr="10.20.0.11:8080",event="response_logged",status=502),
 dict(time="2026-10-14T10:42:21.390Z",source="orders-api",gateway_id="gw-1504",upstream_addr="10.20.0.11:8080",event="response_logged",status=200),
]
CONTEXT = [dict(time="2026-10-14T10:42:18.050Z",source="notification-worker",event="delivery_failed",job_id="unrelated-15")]

def generate():
    if ROOT.exists():
        raise SystemExit("evidence directory already exists; preserve baseline")
    ROOT.mkdir()
    for name, rows in (("gateway-access.jsonl",ACCESS),("gateway-errors.jsonl",ERRORS),("application.jsonl",APP),("context.jsonl",CONTEXT)):
        with (ROOT/name).open("w",encoding="utf-8") as f:
            for row in rows: f.write(json.dumps(row,separators=(",",":"),ensure_ascii=False)+"\n")
    print(f"sources=4 records={sum(map(len,(ACCESS,ERRORS,APP,CONTEXT)))}")

if __name__ == "__main__":
    generate()
