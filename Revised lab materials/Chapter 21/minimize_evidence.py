
import json


ALLOWED_FIELDS = {
    "evidence_id",
    "timestamp",
    "service",
    "event",
    "level",
    "request_id",
    "status",
    "duration_ms",
    "pool_in_use",
    "pool_capacity",
    "timeout_ms",
}


record = {
    "evidence_id": "E21001",
    "timestamp": "2025-11-12T09:42:00.500Z",
    "service": "orders-api",
    "event": "database_pool_acquire_timeout",
    "request_id": "req-21001",
    "pool_in_use": 20,
    "pool_capacity": 20,
    "authorization": "Bearer SYNTHETIC_TOKEN",
    "customer_email": "customer@example.com",
    "request_body": {
        "customer_name": "Synthetic Customer"
    },
}

sanitized = {
    key: value
    for key, value in record.items()
    if key in ALLOWED_FIELDS
}

print(json.dumps(sanitized, indent=2))
