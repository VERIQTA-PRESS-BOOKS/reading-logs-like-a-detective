from pathlib import Path
import gzip
import json
import os

ROOT = Path(__file__).resolve().parent / "evidence"

if ROOT.exists():
    raise SystemExit(
        "Evidence directory already exists. "
        "Preserve it before creating another dataset."
    )

ROOT.mkdir(mode=0o700)


def write_text(relative_path, content):
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        content.strip() + "\n",
        encoding="utf-8",
    )


def write_jsonl(relative_path, records):
    content = "\n".join(
        json.dumps(record, separators=(",", ":"))
        for record in records
    )
    write_text(relative_path, content)


def write_gzip(relative_path, content):
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)

    data = (content.strip() + "\n").encode("utf-8")

    path.write_bytes(
        gzip.compress(data, mtime=0)
    )


# Source 01: Current application log

write_text(
    "host/opt/orders-api/logs/application.log",
    """
2025-10-19T09:00:01Z INFO event=log_opened
2025-10-19T09:02:10Z INFO request_id=req-5110 event=order_received
2025-10-19T09:02:11Z INFO request_id=req-5110 event=order_committed order_id=ORD-5110
2025-10-19T09:02:11Z INFO request_id=req-5110 event=notification_published
2025-10-19T09:02:11Z INFO request_id=req-5110 event=request_completed status=201
""",
)


# Source 02: Previous application log

write_text(
    "host/opt/orders-api/logs/application.log.1",
    """
2025-10-19T08:41:58Z INFO request_id=req-5101 event=order_received
2025-10-19T08:41:59Z INFO request_id=req-5101 event=order_committed order_id=ORD-5101
2025-10-19T08:42:00Z ERROR request_id=req-5101 event=notification_publish_failed error_type=ConnectionError
2025-10-19T08:42:00Z INFO request_id=req-5101 event=request_completed status=503
2025-10-19T08:43:10Z INFO request_id=req-5102 event=order_received
2025-10-19T08:43:11Z INFO request_id=req-5102 event=order_committed order_id=ORD-5102
2025-10-19T08:43:12Z ERROR request_id=req-5102 event=notification_publish_failed error_type=ConnectionError
2025-10-19T08:43:12Z INFO request_id=req-5102 event=request_completed status=503
2025-10-19T08:49:01Z INFO event=dependency_probe dependency=redis outcome=success
""",
)


# Source 03: Compressed application history

write_gzip(
    "host/opt/orders-api/logs/application.log.2.gz",
    """
2025-10-19T07:58:21Z INFO request_id=req-5098 event=order_received
2025-10-19T07:58:21Z INFO request_id=req-5098 event=order_committed order_id=ORD-5098
2025-10-19T07:58:22Z INFO request_id=req-5098 event=notification_published
2025-10-19T07:58:22Z INFO request_id=req-5098 event=request_completed status=201
""",
)


# Source 04: Current gateway access log

write_text(
    "host/var/log/nginx/access.log",
    """
2025-10-19T09:02:11Z request_id=req-5110 method=POST path=/orders status=201 upstream_status=201
""",
)


# Source 05: Rotated gateway access log

write_gzip(
    "host/var/log/nginx/access.log.1.gz",
    """
2025-10-19T08:42:00Z request_id=req-5101 method=POST path=/orders status=503 upstream_status=503
2025-10-19T08:43:12Z request_id=req-5102 method=POST path=/orders status=503 upstream_status=503
2025-10-19T08:44:00Z request_id=health-501 method=GET path=/health/live status=200 upstream_status=200
""",
)


# Source 06: Empty current gateway error log

error_log = ROOT / "host/var/log/nginx/error.log"
error_log.touch()


# Source 07: Application logging configuration

write_text(
    "host/etc/orders-api/logging.conf",
    """
destination=/opt/orders-api/logs/application.log
format=key_value
level=INFO
rotation=hourly
retention_rotations=48
""",
)


# Source 08: Rotation configuration

write_text(
    "host/etc/logrotate.d/orders-api",
    """
/opt/orders-api/logs/application.log {
    hourly
    rotate 48
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
""",
)


# Source 09: Exported Redis runtime evidence

write_jsonl(
    "exports/runtime/redis.jsonl",
    [
        {
            "timestamp": "2025-10-19T08:40:00Z",
            "source": "redis-runtime",
            "event": "container_stopped",
        },
        {
            "timestamp": "2025-10-19T08:48:30Z",
            "source": "redis-runtime",
            "event": "container_started",
        },
        {
            "timestamp": "2025-10-19T08:48:31Z",
            "source": "redis-runtime",
            "event": "service_ready",
        },
    ],
)


# Source 10: Exported notification-worker records

write_jsonl(
    "exports/runtime/notification-worker.jsonl",
    [
        {
            "timestamp": "2025-10-19T08:40:02Z",
            "level": "WARN",
            "service": "notification-worker",
            "event": "queue_connection_failed",
            "error_type": "ConnectionError",
        },
        {
            "timestamp": "2025-10-19T08:42:02Z",
            "level": "WARN",
            "service": "notification-worker",
            "event": "queue_connection_failed",
            "error_type": "ConnectionError",
        },
        {
            "timestamp": "2025-10-19T09:02:12Z",
            "level": "INFO",
            "service": "notification-worker",
            "event": "notification_processed",
            "request_id": "req-5110",
            "order_id": "ORD-5110",
        },
    ],
)


# Source 11: Independent database export

write_text(
    "exports/database/orders.csv",
    """
order_id,request_id,product_id,quantity,created_at
ORD-5098,req-5098,PRODUCT-001,1,2025-10-19T07:58:21Z
ORD-5101,req-5101,PRODUCT-001,2,2025-10-19T08:41:59Z
ORD-5102,req-5102,PRODUCT-002,1,2025-10-19T08:43:11Z
ORD-5110,req-5110,PRODUCT-001,1,2025-10-19T09:02:11Z
""",
)


# Source 12: Collector diagnostics

write_text(
    "collector/agent.log",
    """
2025-10-19T08:39:00Z INFO event=records_read count=240
2025-10-19T08:39:01Z WARN event=export_retry reason=connection_timeout
2025-10-19T08:40:01Z WARN event=export_retry reason=connection_timeout
2025-10-19T08:41:01Z WARN event=buffer_usage utilization=95
2025-10-19T08:42:01Z ERROR event=records_dropped count=120 reason=buffer_full
2025-10-19T08:55:00Z INFO event=export_connection_restored
""",
)


# Source 13: Centralized search response

write_text(
    "exports/central/search-result.json",
    json.dumps(
        {
            "environment": "production",
            "service": "orders-api",
            "request_id": "req-5101",
            "start": "2025-10-19T08:30:00Z",
            "end": "2025-10-19T09:00:00Z",
            "returned_records": 0,
            "records": [],
        },
        indent=2,
    ),
)


# Source 14: Operational context

write_text(
    "context/incident.txt",
    """
Incident: VQ-INC-005
Environment: VERIQTA simulated production
Reported onset: 2025-10-19 08:42 UTC
Affected operation: POST /orders
Initial request identifier: req-5101

Application:
Writes key-value records to a configured file.
Commits orders before publishing notifications.

Gateway:
Records upstream and customer-facing HTTP status.

Redis:
Used for notification event publication.

Database export:
Selected committed orders captured at 09:05 UTC.

Collector:
Experienced delivery failures and reported dropped records.

Central search:
Completed at 09:05 UTC.

Clock synchronization:
Not independently verified.

Coverage:
Supplied records are selected evidence, not full history.

Runtime exports:
Normalized lifecycle and worker evidence.

Recovery:
A successful later transaction is supplied.
No reconciliation evidence is supplied for failed orders.

Evidence:
All files are synthetic training data.
""",
)

files = sorted(
    path for path in ROOT.rglob("*")
    if path.is_file()
)

for path in files:
    os.chmod(path, 0o600)

print(f"Evidence directory: {ROOT}")
print(f"Evidence files created: {len(files)}")
print("Dataset ready for preservation and investigation.")
