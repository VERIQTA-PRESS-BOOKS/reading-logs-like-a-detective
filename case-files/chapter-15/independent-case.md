# VQ-RLD-CASE-015 — The Retry That Appeared Successful

SIMULATED. A GET /api/orders/summary request yielded client status 502. Examine the failure-time evidence independently.

The incident-time NGINX configuration records `proxy_next_upstream error timeout invalid_header; proxy_next_upstream_tries 2;`. A later deployed configuration is not reliable evidence for this incident.

Gateway access, in configured field order:

```json
{"request_id":"gw-1599","connection":"9199","request":"GET /api/orders/summary HTTP/1.1","status":"502","upstream_addr":"10.20.0.12:8080, 10.20.0.11:8080","upstream_status":"502, 502","upstream_connect_time":"-, 0.001","upstream_header_time":"-, -","upstream_response_time":"0.001, 0.024"}
```

NGINX error excerpt A: `11:07:02.100 [error] *9199 connect() failed (111: Connection refused) while connecting to upstream, request: GET /api/orders/summary HTTP/1.1, upstream: http://10.20.0.12:8080/api/orders/summary`

NGINX error excerpt B: `11:07:02.126 [error] *9199 upstream prematurely closed connection while reading response header from upstream, request: GET /api/orders/summary HTTP/1.1, upstream: http://10.20.0.11:8080/api/orders/summary`

Application A states `request_received 11:07:02.111`, `order_summary_completed 11:07:02.119 result=success`, and `response_write_started 11:07:02.121 status=200`. No independent record proves NGINX received this response. A separate application replica reports `request_id=gw-1599` in a record from a different environment; the identity is not globally unique. An unrelated error log at 11:07:02.122 includes the same request path but a different connection identifier.

**Assignment**: (a) build an attempt-by-attempt table preserving raw NGINX comma-separated values; (b) determine which error records can be associated with the client connection, and classify the unrelated record; (c) reconcile application business success and gateway 502 without inventing delivered response bytes; (d) evaluate retry permission for the stated method and incident-time policy; (e) identify three evidence gaps; (f) write a defensible conclusion and distinguish it from a proven root cause. Do not read the worked solution until finished.
