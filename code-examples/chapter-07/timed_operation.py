import json
import time
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


started_at = utc_now()
started_ns = time.monotonic_ns()
time.sleep(0.25)
elapsed_ms = (time.monotonic_ns() - started_ns) / 1_000_000
record = {
    "event": "operation_completed",
    "started_at": started_at,
    "timestamp": utc_now(),
    "duration_ms": round(elapsed_ms, 3),
}
print(json.dumps(record))
