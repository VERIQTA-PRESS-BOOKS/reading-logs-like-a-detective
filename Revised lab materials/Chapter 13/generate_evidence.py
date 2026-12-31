#!/usr/bin/env python3

import csv
import json
from pathlib import Path


ROOT = Path("evidence")

try:
    ROOT.mkdir(mode=0o700, exist_ok=False)
except FileExistsError:
    raise SystemExit("Evidence already exists. Run in a fresh workspace.") from None

DATE = "2025-10-30T"


def timestamp(value):
    return DATE + value + "Z"


def write_jsonl(filename, records):
    with (ROOT / filename).open(
        "x", encoding="utf-8"
    ) as file:
        for record in records:
            file.write(
                json.dumps(
                    record,
                    separators=(",", ":"),
                ) + "\n"
            )


def write_text(filename, content):
    with (ROOT / filename).open(
        "x", encoding="utf-8"
    ) as file:
        file.write(content)


def gateway(
    time, request_id, connection, status,
    duration, address, upstream_status,
    connect, header, response,
    method="POST", path="/orders",
):
    return {
        "timestamp": timestamp(time),
        "service": "nginx",
        "request_id": request_id,
        "connection": connection,
        "method": method,
        "path": path,
        "status": status,
        "request_time": duration,
        "upstream_addr": address,
        "upstream_status": upstream_status,
        "upstream_connect_time": connect,
        "upstream_header_time": header,
        "upstream_response_time": response,
    }


A = "10.20.0.11:8000"
B = "10.20.0.12:8000"

gateway_records = [
    gateway(
        "10:15:01.000", "req-13001", "7811",
        201, "0.182", A, "201",
        "0.001", "0.180", "0.181",
    ),
    gateway(
        "10:15:03.000", "req-13002", "7812",
        502, "0.001", B, "502",
        "-", "-", "0.001",
    ),
    gateway(
        "10:15:05.002", "req-13003", "7813",
        503, "0.218", A, "503",
        "0.001", "0.217", "0.217",
    ),
    gateway(
        "10:15:08.001", "req-13004", "7814",
        504, "2.001", A, "504",
        "0.001", "-", "2.001",
    ),
    gateway(
        "10:15:09.000", "req-13005", "7815",
        200, "0.003", A, "200",
        "0.001", "0.002", "0.002",
        method="GET", path="/health/live",
    ),
    gateway(
        "10:15:09.194", "req-13007", "7817",
        201, "0.194", A, "201",
        "0.001", "0.192", "0.193",
    ),
    gateway(
        "10:15:11.000", "req-13006", "7816",
        201, "0.194", A, "201",
        "0.001", "0.192", "0.193",
    ),
]

write_jsonl(
    "gateway-access.jsonl",
    gateway_records,
)


write_text(
    "gateway-error.log",
    """2025/10/30 10:15:03 [error] 1421#1421: *7812 connect() failed (111: Connection refused) while connecting to upstream, request: "POST /orders HTTP/1.1", upstream: "http://10.20.0.12:8000/orders"
2025/10/30 10:15:08 [error] 1421#1421: *7814 upstream timed out (110: Connection timed out) while reading response header from upstream, request: "POST /orders HTTP/1.1", upstream: "http://10.20.0.11:8000/orders"
""",
)


application_records = []


def app(time, request_id, event, level="INFO", **fields):
    application_records.append({
        "timestamp": timestamp(time),
        "service": "orders-api",
        "instance": "orders-api-a",
        "level": level,
        "request_id": request_id,
        "event": event,
        **fields,
    })


def success(
    request_id, received, committed,
    published, completed, order_id,
    duration, operation_id,
):
    app(
        received, request_id, "order_received",
        operation_id=operation_id,
    )
    app(
        committed, request_id, "order_committed",
        order_id=order_id,
    )
    app(
        published, request_id, "notification_published",
        order_id=order_id,
    )
    app(
        completed, request_id, "request_completed",
        status=201, duration_ms=duration,
    )


success(
    "req-13001",
    "10:15:00.819",
    "10:15:00.900",
    "10:15:00.990",
    "10:15:00.998",
    "ORD-13001",
    179,
    "checkout-699",
)

app(
    "10:15:04.784",
    "req-13003",
    "order_received",
    operation_id="checkout-700",
)

app(
    "10:15:04.821",
    "req-13003",
    "order_committed",
    order_id="ORD-13003",
)

app(
    "10:15:04.997",
    "req-13003",
    "notification_publish_failed",
    level="ERROR",
    order_id="ORD-13003",
    dependency="redis",
    error_type="ConnectionError",
)

app(
    "10:15:05.000",
    "req-13003",
    "request_completed",
    status=503,
    duration_ms=216,
)

app(
    "10:15:06.001",
    "req-13004",
    "order_received",
    operation_id="checkout-701",
)

app(
    "10:15:06.010",
    "req-13004",
    "database_write_started",
)

app(
    "10:15:08.701",
    "req-13004",
    "order_committed",
    order_id="ORD-13004",
)

app(
    "10:15:08.790",
    "req-13004",
    "notification_published",
    order_id="ORD-13004",
)

app(
    "10:15:08.800",
    "req-13004",
    "request_completed",
    status=201,
    duration_ms=2799,
)

app(
    "10:15:08.999",
    "req-13005",
    "request_completed",
    status=200,
    path="/health/live",
)

success(
    "req-13007",
    "10:15:09.001",
    "10:15:09.150",
    "10:15:09.190",
    "10:15:09.192",
    "ORD-13007",
    191,
    "checkout-701",
)

success(
    "req-13006",
    "10:15:10.807",
    "10:15:10.900",
    "10:15:10.990",
    "10:15:10.998",
    "ORD-13006",
    191,
    "checkout-702",
)

write_jsonl(
    "application.jsonl",
    application_records,
)


write_text(
    "service-manager.log",
    """2025-10-30T10:14:57Z orders-prod-b systemd[1]: Starting Orders API...
2025-10-30T10:14:58Z orders-prod-b orders-api[6201]: ERROR event=startup_failed reason=missing_required_configuration variable=DB_HOST
2025-10-30T10:14:58Z orders-prod-b systemd[1]: orders-api.service: Main process exited, code=exited, status=1/FAILURE
2025-10-30T10:14:58Z orders-prod-b systemd[1]: orders-api.service: Failed with result 'exit-code'.
""",
)


orders = [
    (
        "ORD-13001", "req-13001",
        "checkout-699", "10:15:00.890",
    ),
    (
        "ORD-13003", "req-13003",
        "checkout-700", "10:15:04.810",
    ),
    (
        "ORD-13004", "req-13004",
        "checkout-701", "10:15:08.690",
    ),
    (
        "ORD-13007", "req-13007",
        "checkout-701", "10:15:09.140",
    ),
    (
        "ORD-13006", "req-13006",
        "checkout-702", "10:15:10.890",
    ),
]

with (ROOT / "orders.csv").open(
    "x", encoding="utf-8", newline=""
) as file:
    writer = csv.writer(file)

    writer.writerow([
        "order_id",
        "request_id",
        "operation_id",
        "created_at",
    ])

    for order_id, request_id, operation_id, created in orders:
        writer.writerow([
            order_id,
            request_id,
            operation_id,
            timestamp(created),
        ])


client_records = [
    {
        "timestamp": timestamp("10:15:06.000"),
        "request_id": "req-13004",
        "operation_id": "checkout-701",
        "event": "request_started",
        "attempt": 1,
    },
    {
        "timestamp": timestamp("10:15:08.005"),
        "request_id": "req-13004",
        "operation_id": "checkout-701",
        "event": "response_received",
        "status": 504,
        "attempt": 1,
    },
    {
        "timestamp": timestamp("10:15:09.000"),
        "request_id": "req-13007",
        "operation_id": "checkout-701",
        "event": "request_started",
        "attempt": 2,
    },
    {
        "timestamp": timestamp("10:15:09.198"),
        "request_id": "req-13007",
        "operation_id": "checkout-701",
        "event": "response_received",
        "status": 201,
        "attempt": 2,
    },
]

write_jsonl("client.jsonl", client_records)


write_text(
    "gateway-config.txt",
    """# Relevant effective configuration excerpt
proxy_connect_timeout 1s;
proxy_send_timeout 5s;
proxy_read_timeout 2s;
proxy_next_upstream off;
proxy_intercept_errors off;
proxy_ignore_client_abort off;

# Upstream instances
# orders-api-a = 10.20.0.11:8000
# orders-api-b = 10.20.0.12:8000
""",
)


write_text(
    "incident-context.txt",
    """Incident: VQ-INC-013
Environment: synthetic production evidence
Date: 2025-10-30
Timezone: UTC

Evidence contains selected records, not a complete
production traffic population.

For this exercise, clocks are assumed aligned
within 1 millisecond.

Gateway access timestamps represent request completion.

The database CSV is an independent committed-state
export collected after the incident.

created_at is a stored creation timestamp, not an
independently measured transaction commit timestamp.

operation_id is a synthetic business correlation field.

No effective idempotency enforcement is present.

No Redis server records, database lock records,
packet captures or full deployment history are supplied.

Application request_completed describes the response
produced by the application, not confirmed delivery
to the original client.
""",
)

print("Created eight evidence files.")

print("Gateway records:", len(gateway_records))
print("Application records:", len(application_records))
print("Database rows:", len(orders))
print("Client records:", len(client_records))