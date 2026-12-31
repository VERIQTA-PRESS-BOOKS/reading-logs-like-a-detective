import json
import os
from datetime import datetime, timezone

import psycopg
import redis


def log(service, level, event, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(
            timespec="milliseconds"
        ),
        "level": level,
        "service": service,
        "event": event,
        **fields,
    }

    print(
        json.dumps(record, separators=(",", ":")),
        flush=True,
    )


def database_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "postgres"),
        port=5432,
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        options="-c statement_timeout=3000",
        application_name=os.getenv(
            "SERVICE_NAME", "veriqta-lab"
        ),
    )


def redis_connection():
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=6379,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=5,
    )
