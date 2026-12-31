import json
import re
import time
import uuid

import psycopg
import redis
from flask import Flask, g, jsonify, request

from common import (
    database_connection,
    log,
    redis_connection,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

SERVICE = "orders-api"
QUEUE = "orders.notifications"


@app.before_request
def initialize_request():
    supplied = request.headers.get("X-Request-ID", "")

    if re.fullmatch(r"[A-Za-z0-9._-]{1,64}", supplied):
        g.request_id = supplied
    else:
        g.request_id = f"req-{uuid.uuid4().hex}"

    g.started = time.monotonic()


@app.after_request
def record_response(response):
    response.headers["X-Request-ID"] = g.request_id

    duration_ms = round(
        (time.monotonic() - g.started) * 1000, 2
    )

    log(
        SERVICE,
        "INFO",
        "request_completed",
        request_id=g.request_id,
        method=request.method,
        path=request.path,
        status=response.status_code,
        duration_ms=duration_ms,
    )

    return response


@app.get("/health/live")
def liveness():
    return jsonify(
        status="alive",
        service=SERVICE,
    )


@app.get("/health/ready")
def readiness():
    checks = {}

    try:
        with database_connection() as connection:
            connection.execute("SELECT 1")

        checks["postgres"] = "ok"

    except psycopg.Error:
        checks["postgres"] = "failed"

    try:
        redis_connection().ping()
        checks["redis"] = "ok"

    except redis.exceptions.RedisError:
        checks["redis"] = "failed"

    ready = all(
        value == "ok"
        for value in checks.values()
    )

    log(
        SERVICE,
        "INFO" if ready else "WARN",
        "readiness_checked",
        request_id=g.request_id,
        checks=checks,
    )

    return jsonify(
        status="ready" if ready else "not_ready",
        checks=checks,
    ), 200 if ready else 503


@app.post("/orders")
def create_order():
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify(error="invalid_json"), 400

    product_id = payload.get("product_id")
    quantity = payload.get("quantity")

    if (
        not isinstance(product_id, str)
        or not product_id.strip()
        or len(product_id) > 100
        or type(quantity) is not int
        or not 1 <= quantity <= 1000
    ):
        return jsonify(error="invalid_order"), 400

    order_id = f"ORD-{uuid.uuid4().hex[:16]}"

    context = {
        "request_id": g.request_id,
        "order_id": order_id,
    }

    log(
        SERVICE,
        "INFO",
        "order_received",
        product_id=product_id,
        quantity=quantity,
        **context,
    )

    try:
        with database_connection() as connection:
            connection.execute(
                """
                INSERT INTO orders (
                    order_id,
                    request_id,
                    product_id,
                    quantity
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    order_id,
                    g.request_id,
                    product_id,
                    quantity,
                ),
            )

        log(
            SERVICE,
            "INFO",
            "order_committed",
            **context,
        )

    except psycopg.Error as error:
        log(
            SERVICE,
            "ERROR",
            "order_write_failed",
            error_type=type(error).__name__,
            sqlstate=error.sqlstate,
            **context,
        )

        return jsonify(
            error="database_operation_failed",
            order_id=order_id,
            commit_outcome="unverified",
        ), 503

    event = {
        "event_id": uuid.uuid4().hex,
        "event_type": "order.created",
        "request_id": g.request_id,
        "order_id": order_id,
    }

    try:
        redis_connection().rpush(
            QUEUE,
            json.dumps(event),
        )

        log(
            SERVICE,
            "INFO",
            "notification_published",
            event_id=event["event_id"],
            queue=QUEUE,
            **context,
        )

    except redis.exceptions.RedisError as error:
        log(
            SERVICE,
            "ERROR",
            "notification_publish_failed",
            error_type=type(error).__name__,
            event_id=event["event_id"],
            **context,
        )

        return jsonify(
            error="notification_unavailable",
            order_id=order_id,
            order_committed=True,
        ), 503

    return jsonify(
        status="created",
        order_id=order_id,
        event_id=event["event_id"],
    ), 201
