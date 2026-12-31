
import json
import os
import threading
import time
import uuid

from contextlib import contextmanager
from datetime import datetime, timezone

from flask import Flask, Response, g, jsonify, request

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.trace import SpanKind, Status, StatusCode


MODE = os.environ.get("LAB_MODE", "defective")

if MODE not in {"defective", "corrected"}:
    raise RuntimeError("Unsupported laboratory mode")

SERVICE = "orders-api-observability"
POOL_SIZE = 4
ACQUIRE_TIMEOUT = 0.4

pool = threading.BoundedSemaphore(POOL_SIZE)

app = Flask(__name__)

provider = TracerProvider(
    resource=Resource.create({
        "service.name": SERVICE,
        "service.version": MODE,
    })
)

provider.add_span_processor(
    BatchSpanProcessor(
        OTLPSpanExporter(
            endpoint=os.environ.get(
                "OTEL_EXPORTER_OTLP_ENDPOINT",
                "http://otel-collector:4317",
            ),
            insecure=True,
        )
    )
)

trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)


REQUESTS = Counter(
    "lab_http_requests_total",
    "Completed laboratory requests",
    ["mode", "status"],
)

DURATION = Histogram(
    "lab_http_request_duration_seconds",
    "Application request duration",
    ["mode"],
    buckets=(
        0.01, 0.025, 0.05, 0.1,
        0.25, 0.5, 1, 2, 5,
    ),
)

POOL_USED = Gauge(
    "lab_db_pool_in_use",
    "Simulated connections currently occupied",
    ["mode"],
)

POOL_CAPACITY = Gauge(
    "lab_db_pool_capacity",
    "Simulated connection pool capacity",
    ["mode"],
)

POOL_WAITING = Gauge(
    "lab_db_pool_waiting",
    "Requests attempting to acquire connections",
    ["mode"],
)

POOL_TIMEOUTS = Counter(
    "lab_db_pool_timeouts_total",
    "Connection acquisition timeouts",
    ["mode"],
)

ACQUIRE_DURATION = Histogram(
    "lab_db_pool_acquire_duration_seconds",
    "Connection acquisition duration",
    ["mode"],
    buckets=(
        0.001, 0.01, 0.025, 0.05,
        0.1, 0.25, 0.5, 1,
    ),
)

HOLD_DURATION = Histogram(
    "lab_db_connection_hold_seconds",
    "Connection ownership duration",
    ["mode"],
    buckets=(
        0.01, 0.025, 0.05, 0.1,
        0.25, 0.5, 1, 2,
    ),
)

QUERY_DURATION = Histogram(
    "lab_db_query_duration_seconds",
    "Simulated database operation duration",
    ["mode"],
    buckets=(
        0.005, 0.01, 0.025, 0.05,
        0.1, 0.25, 0.5, 1,
    ),
)

POOL_CAPACITY.labels(MODE).set(POOL_SIZE)
POOL_USED.labels(MODE).set(0)
POOL_WAITING.labels(MODE).set(0)
POOL_TIMEOUTS.labels(MODE).inc(0)


def emit(event, level="INFO", **fields):
    context = trace.get_current_span().get_span_context()

    record = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(timespec="milliseconds"),
        "level": level,
        "service": SERVICE,
        "mode": MODE,
        "event": event,
        **fields,
    }

    if context.is_valid:
        record["trace_id"] = format(
            context.trace_id, "032x"
        )
        record["span_id"] = format(
            context.span_id, "016x"
        )

    print(
        json.dumps(record, separators=(",", ":")),
        flush=True,
    )


class PoolTimeout(Exception):
    pass


@contextmanager
def connection():
    with tracer.start_as_current_span("db.pool.acquire"):
        started = time.monotonic()

        POOL_WAITING.labels(MODE).inc()

        try:
            acquired = pool.acquire(
                timeout=ACQUIRE_TIMEOUT
            )
        finally:
            POOL_WAITING.labels(MODE).dec()

        elapsed = time.monotonic() - started

        ACQUIRE_DURATION.labels(MODE).observe(elapsed)

        if not acquired:
            POOL_TIMEOUTS.labels(MODE).inc()

            emit(
                "database_connection_timeout",
                level="ERROR",
                request_id=g.request_id,
                duration_ms=round(elapsed * 1000, 2),
            )

            raise PoolTimeout(
                "Simulated connection pool exhausted"
            )

    held_since = time.monotonic()
    POOL_USED.labels(MODE).inc()

    try:
        with tracer.start_as_current_span(
            "db.connection.held"
        ):
            yield

    finally:
        elapsed = time.monotonic() - held_since

        POOL_USED.labels(MODE).dec()
        pool.release()

        HOLD_DURATION.labels(MODE).observe(elapsed)

        emit(
            "connection_released",
            request_id=g.request_id,
            hold_ms=round(elapsed * 1000, 2),
        )


def query_order():
    with tracer.start_as_current_span("db.query"):
        started = time.monotonic()

        # Controlled simulated database operation.
        time.sleep(0.020)

        QUERY_DURATION.labels(MODE).observe(
            time.monotonic() - started
        )

        return {
            "order_id": uuid.uuid4().hex,
            "status": "created",
        }


def serialize_order(order):
    with tracer.start_as_current_span(
        "order.response.serialize"
    ):
        # Controlled delay representing expensive work.
        # This is not a CPU-intensive workload.
        time.sleep(0.250)

        return json.dumps(order)


@app.get("/health")
def health():
    return jsonify(status="ready", mode=MODE)


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        content_type=CONTENT_TYPE_LATEST,
    )


@app.post("/orders")
def orders():
    g.request_id = f"req-{uuid.uuid4().hex}"

    started = time.monotonic()
    status = 500

    with tracer.start_as_current_span(
        "POST /orders",
        kind=SpanKind.SERVER,
    ) as span:

        span.set_attribute("http.request.method", "POST")
        span.set_attribute("http.route", "/orders")
        span.set_attribute("lab.mode", MODE)
        span.set_attribute("request.id", g.request_id)

        emit(
            "order_received",
            request_id=g.request_id,
        )

        try:
            if MODE == "defective":
                with connection():
                    order = query_order()
                    body = serialize_order(order)

            else:
                with connection():
                    order = query_order()

                body = serialize_order(order)

            status = 201

            return Response(
                body,
                status=status,
                content_type="application/json",
            )

        except PoolTimeout:
            status = 503

            span.set_status(
                Status(StatusCode.ERROR)
            )

            return jsonify(
                error="connection_pool_timeout"
            ), status

        finally:
            elapsed = time.monotonic() - started

            REQUESTS.labels(
                MODE, str(status)
            ).inc()

            context = span.get_span_context()

            exemplar = (
                {
                    "trace_id": format(
                        context.trace_id, "032x"
                    )
                }
                if context.is_valid
                and context.trace_flags.sampled
                else None
            )

            DURATION.labels(MODE).observe(
                elapsed,
                exemplar=exemplar,
            )

            span.set_attribute(
                "http.response.status_code",
                status,
            )

            if status >= 500:
                span.set_status(
                    Status(StatusCode.ERROR)
                )

            emit(
                "request_completed",
                request_id=g.request_id,
                status=status,
                duration_ms=round(elapsed * 1000, 2),
            )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8000,
        threaded=True,
        debug=False,
        use_reloader=False,
    )
