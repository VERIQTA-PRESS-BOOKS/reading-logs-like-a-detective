#!/usr/bin/env python3

import json

from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path("evidence")

START = datetime(
    2025, 10, 23, 8, 0,
    tzinfo=timezone.utc
)

MINUTES = 120
REQUESTS_PER_MINUTE = 200


def timestamp(minute, offset_ms=0):

    value = START + timedelta(
        minutes=minute,
        milliseconds=offset_ms
    )

    return value.isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


def write_jsonl(path, records):

    with path.open("x", encoding="utf-8") as output:

        for record in records:

            output.write(
                json.dumps(
                    record,
                    separators=(",", ":")
                ) + "\n"
            )


def generate():

    ROOT.mkdir(exist_ok=False)

    gateway = []
    application = []
    pool = []
    scheduler = []
    dependencies = []

    for minute in range(MINUTES):

        incident_period = minute >= 60

        refresh_active = (
            incident_period
            and minute % 5 == 0
        )

        if minute == 60:

            scheduler.append({
                "timestamp": timestamp(minute),
                "service": "deployment-controller",
                "event": "configuration_activated",
                "instance": "orders-api-b",
                "revision": "refresh-v2"
            })

        if refresh_active:

            scheduler.extend([
                {
                    "timestamp": timestamp(minute, 100),
                    "service": "cache-refresh",
                    "instance": "orders-api-b",
                    "event": "refresh_started",
                    "job_id": f"refresh-{minute}",
                    "revision": "refresh-v2"
                },
                {
                    "timestamp": timestamp(minute, 200),
                    "service": "cache-refresh",
                    "instance": "orders-api-b",
                    "event": "connections_acquired",
                    "job_id": f"refresh-{minute}",
                    "pool": "redis-client",
                    "connections": 20
                },
                {
                    "timestamp": timestamp(minute, 20000),
                    "service": "cache-refresh",
                    "instance": "orders-api-b",
                    "event": "connections_released",
                    "job_id": f"refresh-{minute}",
                    "pool": "redis-client",
                    "connections": 20
                },
                {
                    "timestamp": timestamp(minute, 20100),
                    "service": "cache-refresh",
                    "instance": "orders-api-b",
                    "event": "refresh_completed",
                    "job_id": f"refresh-{minute}"
                }
            ])

        for instance in (
            "orders-api-a",
            "orders-api-b"
        ):

            saturated = (
                refresh_active
                and instance == "orders-api-b"
            )

            pool.append({
                "timestamp": timestamp(minute, 1000),
                "service": "orders-api",
                "instance": instance,
                "event": "pool_snapshot",
                "pool": "redis-client",
                "capacity": 20,
                "in_use": 20 if saturated else 4,
                "available": 0 if saturated else 16,
                "refresh_owned": 20 if saturated else 0
            })

            pool.append({
                "timestamp": timestamp(minute, 21000),
                "service": "orders-api",
                "instance": instance,
                "event": "pool_snapshot",
                "pool": "redis-client",
                "capacity": 20,
                "in_use": 4,
                "available": 16,
                "refresh_owned": 0
            })

        dependencies.extend([
            {
                "timestamp": timestamp(minute, 5000),
                "service": "postgres",
                "event": "dependency_probe",
                "observer": "independent-monitor",
                "result": "success",
                "duration_ms": 8
            },
            {
                "timestamp": timestamp(minute, 5000),
                "service": "redis",
                "event": "dependency_probe",
                "observer": "independent-monitor",
                "result": "success",
                "duration_ms": 2
            }
        ])

        for index in range(REQUESTS_PER_MINUTE):

            number = (
                minute * REQUESTS_PER_MINUTE
                + index
            )

            request_id = f"req-{number:06d}"
            order_id = f"ORD-{number:06d}"

            instance = (
                "orders-api-a"
                if index % 2 == 0
                else "orders-api-b"
            )

            offset = index * 280

            failed = (
                refresh_active
                and instance == "orders-api-b"
                and index < 60
            )

            status = 503 if failed else 201

            duration = (
                2010 + index % 40
                if failed
                else 70 + index % 51
            )

            common = {
                "service": "orders-api",
                "instance": instance,
                "request_id": request_id
            }

            application.append({
                **common,
                "timestamp": timestamp(minute, offset),
                "level": "INFO",
                "event": "order_received"
            })

            application.append({
                **common,
                "timestamp": timestamp(minute, offset + 10),
                "level": "INFO",
                "event": "order_committed",
                "order_id": order_id
            })

            if failed:

                application.append({
                    **common,
                    "timestamp": timestamp(
                        minute, offset + duration - 5
                    ),
                    "level": "ERROR",
                    "event": "notification_publish_failed",
                    "order_id": order_id,
                    "error_type": "PoolAcquireTimeout",
                    "pool": "redis-client",
                    "acquire_timeout_ms": 2000,
                    "phase": "acquire_connection"
                })

            else:

                application.append({
                    **common,
                    "timestamp": timestamp(
                        minute, offset + duration - 5
                    ),
                    "level": "INFO",
                    "event": "notification_published",
                    "order_id": order_id,
                    "event_id": f"evt-{number:06d}"
                })

            application.append({
                **common,
                "timestamp": timestamp(
                    minute, offset + duration
                ),
                "level": "INFO",
                "event": "request_completed",
                "status": status,
                "duration_ms": duration
            })

            gateway.append({
                "timestamp": timestamp(
                    minute, offset + duration + 5
                ),
                "service": "nginx",
                "request_id": request_id,
                "upstream_instance": instance,
                "method": "POST",
                "path": "/orders",
                "status": status,
                "duration_ms": duration + 5
            })

    collections = {
        "gateway.jsonl": gateway,
        "application.jsonl": application,
        "pool.jsonl": pool,
        "scheduler.jsonl": scheduler,
        "dependencies.jsonl": dependencies
    }

    for filename, records in collections.items():

        records.sort(
            key=lambda record: record["timestamp"]
        )

        write_jsonl(
            ROOT / filename,
            records
        )

        print(
            f"{filename}: {len(records)} records"
        )

    context = """Incident: VQ-INC-009
Environment: Synthetic production order platform

Observation period:
  2025-10-23 08:00:00 UTC to 10:00:00 UTC

Request population:
  One gateway record per completed request.
  One terminal application record per request.
  Request IDs are unique within this collection.

Architecture:
  Two application instances.
  Shared PostgreSQL and Redis dependencies.
  Separate Redis client connection pools.
  Pool capacity: 20 connections per instance.

Instrumentation:
  Pool snapshots report local connection ownership.
  Dependency probes use independent connections.
  Application duration fields are modeled elapsed times.

Evidence limitations:
  No persisted database snapshot is supplied.
  No Redis server-side command history is supplied.
  No packet capture is supplied.
  Cross-host clock uncertainty is omitted from this
  deterministic teaching fixture.

All records are constructed training evidence.
"""

    with (ROOT / "context.txt").open(
        "x", encoding="utf-8"
    ) as output:

        output.write(context)


if __name__ == "__main__":

    try:
        generate()
    except FileExistsError as error:
        raise SystemExit(
            f"Evidence path already exists: {error.filename}. "
            "Keep the existing evidence and start in a fresh investigation directory."
        ) from None
