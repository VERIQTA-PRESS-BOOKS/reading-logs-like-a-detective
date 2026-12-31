#!/usr/bin/env python3

import argparse
import json

from datetime import datetime, timedelta, timezone
from pathlib import Path


BASE = datetime(
    2025, 10, 14, 14, 0,
    tzinfo=timezone.utc,
)

TARGET_REQUEST = "req-8607"


def timestamp(milliseconds):
    value = BASE + timedelta(
        milliseconds=milliseconds
    )

    return value.isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


def emit(
    stream,
    milliseconds,
    service,
    level,
    request_id,
    event,
    **attributes,
):
    record = {
        "timestamp": timestamp(milliseconds),
        "service": service,
        "level": level,
        "request_id": request_id,
        "event": event,
    }

    record.update(attributes)

    stream.write(
        json.dumps(
            record,
            separators=(",", ":"),
        ) + "\n"
    )


def emit_incident(stream, start):

    emit(
        stream,
        start + 1,
        "orders-api",
        "INFO",
        TARGET_REQUEST,
        "inventory_lookup_started",
        attempt=1,
    )

    emit(
        stream,
        start + 251,
        "orders-api",
        "ERROR",
        TARGET_REQUEST,
        "inventory_timeout",
        attempt=1,
        timeout_ms=250,
    )

    emit(
        stream,
        start + 255,
        "orders-api",
        "WARN",
        TARGET_REQUEST,
        "order_abandoned",
        reason="inventory_timeout",
    )

    emit(
        stream,
        start + 421,
        "inventory-service",
        "INFO",
        TARGET_REQUEST,
        "inventory_lookup_completed",
        attempt=1,
        duration_ms=420,
        result="found",
    )

    emit(
        stream,
        start + 430,
        "orders-api",
        "INFO",
        TARGET_REQUEST,
        "investigator_note",
        message="ERROR observed by caller",
    )


def main():

    parser = argparse.ArgumentParser(
        description="Generate synthetic log evidence."
    )

    parser.add_argument(
        "--normal",
        type=int,
        default=60000,
        help="Number of routine records.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evidence/events.jsonl"),
    )

    args = parser.parse_args()

    if args.normal < 30002:
        parser.error(
            "--normal must be at least 30002"
        )

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    services = (
        "orders-api",
        "inventory-service",
        "notification-worker",
    )

    events = (
        "request_complete",
        "inventory_checked",
        "notification_processed",
    )

    try:
        output = args.output.open(
            "x",
            encoding="utf-8",
        )
    except FileExistsError:
        parser.error(
            "Refusing to overwrite existing evidence"
        )

    with output:

        for i in range(args.normal):

            index = i % 3

            emit(
                output,
                i * 20,
                services[index],
                "INFO",
                f"req-{100000 + i}",
                events[index],
                duration_ms=i % 37 + 8,
            )

            if i == 30000:

                emit_incident(
                    output,
                    i * 20,
                )

                output.write(
                    '{"level":"INFO","event":\n'
                )

    print(f"Evidence file: {args.output}")
    print(f"Routine records: {args.normal}")
    print("Incident records: 5")
    print("Malformed physical lines: 1")
    print(f"Total physical lines: {args.normal + 6}")


if __name__ == "__main__":
    main()
