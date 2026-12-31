import json
import time

import redis

from common import log, redis_connection

SERVICE = "notification-worker"
QUEUE = "orders.notifications"


def main():
    client = redis_connection()

    log(
        SERVICE,
        "INFO",
        "worker_started",
        queue=QUEUE,
    )

    while True:
        try:
            item = client.blpop(
                QUEUE,
                timeout=2,
            )

            if item is None:
                continue

            _, raw_event = item

            try:
                event = json.loads(raw_event)

                context = {
                    "event_id": event["event_id"],
                    "request_id": event["request_id"],
                    "order_id": event["order_id"],
                }

            except (
                json.JSONDecodeError,
                KeyError,
                TypeError,
            ) as error:
                log(
                    SERVICE,
                    "ERROR",
                    "invalid_event",
                    error_type=type(error).__name__,
                )
                continue

            log(
                SERVICE,
                "INFO",
                "notification_received",
                **context,
            )

            # Simulate notification processing.
            # No external email or SMS is sent.
            time.sleep(0.1)

            log(
                SERVICE,
                "INFO",
                "notification_processed",
                **context,
            )

        except redis.exceptions.RedisError as error:
            log(
                SERVICE,
                "WARN",
                "queue_connection_failed",
                error_type=type(error).__name__,
            )

            time.sleep(2)


if __name__ == "__main__":
    main()
