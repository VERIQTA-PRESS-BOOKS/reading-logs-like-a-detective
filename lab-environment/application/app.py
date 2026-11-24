import json
import os
import uuid
from datetime import datetime, timezone

import psycopg
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_SETTINGS = {
    "host": os.environ.get("DB_HOST", "postgres"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "veriqta_orders"),
    "user": os.environ.get("DB_USER", "orders_app"),
    "password": os.environ["DB_PASSWORD"],
    "connect_timeout": 3,
}
redis_client = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=int(os.environ.get("REDIS_PORT", "6379")),
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
)


def log_event(level, event, request_id=None, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "level": level,
        "service": "orders-api",
        "event": event,
    }
    if request_id is not None:
        record["request_id"] = request_id
    record.update(fields)
    print(json.dumps(record), flush=True)


@app.get("/health/live")
def liveness():
    return jsonify(service="orders-api", status="alive"), 200


@app.get("/health/ready")
def readiness():
    try:
        with psycopg.connect(**DB_SETTINGS) as conn:
            conn.execute("SELECT 1").fetchone()
        redis_client.ping()
        return jsonify(service="orders-api", status="ready"), 200
    except (psycopg.Error, redis.RedisError) as error:
        log_event("ERROR", "readiness_failed",
                  error_type=type(error).__name__)
        return jsonify(service="orders-api", status="not_ready"), 503


@app.post("/orders")
def create_order():
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="JSON object required", request_id=request_id), 400
    product_id = payload.get("product_id")
    quantity = payload.get("quantity")
    if (not isinstance(product_id, str)
            or not product_id.strip() or len(product_id) > 100
            or type(quantity) is not int or not 1 <= quantity <= 100):
        return jsonify(error="invalid order fields", request_id=request_id), 400

    order_id = str(uuid.uuid4())
    log_event("INFO", "order_received", request_id, order_id=order_id)
    try:
        with psycopg.connect(**DB_SETTINGS) as conn:
            conn.execute(
                "INSERT INTO orders (order_id, product_id, quantity) VALUES (%s, %s, %s)",
                (order_id, product_id, quantity),
            )
        log_event("INFO", "order_committed", request_id, order_id=order_id)
    except psycopg.Error as error:
        log_event("ERROR", "database_operation_failed", request_id,
                  order_id=order_id, error_type=type(error).__name__)
        return jsonify(error="database operation failed",
                       request_id=request_id, order_id=order_id), 503

    event = {
        "event": "order_created",
        "request_id": request_id,
        "order_id": order_id,
    }
    try:
        redis_client.lpush("orders:events", json.dumps(event))
        log_event("INFO", "notification_queued", request_id,
                  order_id=order_id)
    except redis.RedisError as error:
        log_event("ERROR", "notification_publication_failed", request_id,
                  order_id=order_id, error_type=type(error).__name__)
        return jsonify(error="notification publication failed",
                       request_id=request_id, order_id=order_id,
                       order_persisted=True), 503

    return jsonify(order_id=order_id, request_id=request_id,
                   status="created"), 201
