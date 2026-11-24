#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BASE_URL="http://127.0.0.1:8080"
code=""
for attempt in $(seq 1 30); do
  code="$(curl --max-time 3 -sS -o /dev/null -w '%{http_code}' "$BASE_URL/health/ready" 2>/dev/null || true)"
  [[ "$code" == "200" ]] && break
  sleep 2
done
[[ "$code" == "200" ]] || { echo 'FAIL: readiness not 200' >&2; exit 1; }
body="$(mktemp)"; trap 'rm -f "$body"' EXIT
status="$(curl -sS --max-time 15 -o "$body" -w '%{http_code}' -H 'Content-Type: application/json' -d '{"product_id":"item-100","quantity":2}' "$BASE_URL/orders")"
[[ "$status" == "201" ]] || { echo "FAIL: expected 201 got $status" >&2; cat "$body"; exit 1; }
order_id="$(python3 - "$body" <<'PY'
import json,sys,uuid
r=json.load(open(sys.argv[1]))
assert r["status"]=="created"
print(str(uuid.UUID(r["order_id"])))
PY
)"
row_count="$(docker compose exec -T postgres psql -U orders_app -d veriqta_orders -tAc "SELECT COUNT(*) FROM orders WHERE order_id = '$order_id';" | tr -d '[:space:]')"
[[ "$row_count" == "1" ]] || { echo "FAIL: DB row missing" >&2; exit 1; }
for attempt in $(seq 1 30); do
  if docker compose logs --no-log-prefix notification-worker 2>&1 |
     grep -F '"event": "notification_processed"' |
     grep -F '"order_id": "'"$order_id"'"' >/dev/null; then
     echo "PASS: HTTP 201, DB row and worker event for $order_id"; exit 0
  fi
  sleep 1
done
echo "FAIL: worker event missing for $order_id" >&2
exit 1
