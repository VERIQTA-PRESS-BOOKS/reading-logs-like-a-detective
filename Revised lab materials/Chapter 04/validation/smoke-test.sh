#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

source validation/lab-scope.sh
verify_lab_scope orders-api postgres notification-worker

REQUEST_ID="smoke-$(python3 -c \
  'import uuid; print(uuid.uuid4().hex)')"

echo "[1/5] Checking liveness"

curl -fsS --max-time 20 \
  "$BASE_URL/health/live" |
  jq -e '.status == "alive"' >/dev/null

echo "[2/5] Checking readiness"

curl -fsS --max-time 20 \
  "$BASE_URL/health/ready" |
  jq -e '.status == "ready"' >/dev/null

echo "[3/5] Creating order"

RESPONSE=$(curl -fsS --max-time 20 \
  -X POST "$BASE_URL/orders" \
  -H 'Content-Type: application/json' \
  -H "X-Request-ID: $REQUEST_ID" \
  -d '{"product_id":"SMOKE-001","quantity":1}')

ORDER_ID=$(jq -er '.order_id' <<< "$RESPONSE")
EVENT_ID=$(jq -er '.event_id' <<< "$RESPONSE")

jq -e '.status == "created"' \
  <<< "$RESPONSE" >/dev/null

echo "[4/5] Verifying persisted order"

ROWS=$(docker compose exec -T postgres sh -c \
  'psql -X -At -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" -d "$POSTGRES_DB"' <<SQL
SELECT order_id, request_id FROM orders
WHERE request_id = '$REQUEST_ID';
SQL
)

if [[ "$ROWS" != "$ORDER_ID|$REQUEST_ID" ]]; then
    echo "FAIL: unexpected database result"
    exit 1
fi

echo "[5/5] Waiting for worker processing"

for attempt in $(seq 1 20); do
    if docker compose logs \
        --no-color \
        --no-log-prefix \
        notification-worker |
        jq -R -e -s \
        --arg request "$REQUEST_ID" \
        --arg event "$EVENT_ID" \
        --arg order "$ORDER_ID" \
        '
        split("\n") |
        map(try fromjson catch empty) |
        any(
            .event == "notification_processed"
            and .request_id == $request
            and .event_id == $event
            and .order_id == $order
        )
        ' >/dev/null
    then
        echo "PASS: healthy transaction verified"
        echo "Request: $REQUEST_ID"
        echo "Order:   $ORDER_ID"
        echo "Event:   $EVENT_ID"
        exit 0
    fi

    sleep 1
done

echo "FAIL: worker processing not verified"
exit 1
