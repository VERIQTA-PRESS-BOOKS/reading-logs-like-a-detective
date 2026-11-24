import json
import os
import time
from datetime import datetime, timezone

import redis

client = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=int(os.environ.get("REDIS_PORT", "6379")),
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=5,
)


def log_event(level, event, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "level": level,
        "service": "notification-worker",
        "event": event,
    }
    record.update(fields)
    print(json.dumps(record), flush=True)


def main():
    log_event("INFO", "worker_started")
    while True:
        try:
            result = client.brpop("orders:events", timeout=3)
            if result is None:
                continue
            _, raw = result
            event = json.loads(raw)
            log_event("INFO", "notification_processed",
                      request_id=event.get("request_id"),
                      order_id=event.get("order_id"))
        except redis.RedisError as error:
            log_event("ERROR", "queue_read_failed",
                      error_type=type(error).__name__)
            time.sleep(2)
        except (ValueError, TypeError) as error:
            log_event("ERROR", "invalid_event",
                      error_type=type(error).__name__)


if __name__ == "__main__":
    main()
