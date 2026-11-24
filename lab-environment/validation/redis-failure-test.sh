#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BASE_URL=http://127.0.0.1:8080
id="$(python3 -c 'import uuid;print(uuid.uuid4())')"
body="$(mktemp)"; trap 'rm -f "$body"' EXIT
docker compose stop redis
sleep 2
live="$(curl -sS -o /dev/null -w '%{http_code}' "$BASE_URL/health/live")"
ready="$(curl -sS -o /dev/null -w '%{http_code}' "$BASE_URL/health/ready")"
status="$(curl -sS --max-time 20 -o "$body" -w '%{http_code}' -H 'Content-Type: application/json' -H "X-Request-ID: $id" -d '{"product_id":"failure-demo","quantity":1}' "$BASE_URL/orders")"
[[ "$live" == "200" && "$ready" == "503" && "$status" == "503" ]] || { echo "FAIL: live=$live ready=$ready order=$status"; exit 1; }
order_id="$(python3 - "$body" <<'PY'
import json,sys,uuid
r=json.load(open(sys.argv[1]))
assert r["error"]=="notification publication failed"
assert r["order_persisted"] is True
print(str(uuid.UUID(r["order_id"])))
PY
)"
count="$(docker compose exec -T postgres psql -U orders_app -d veriqta_orders -tAc "SELECT COUNT(*) FROM orders WHERE order_id = '$order_id';" | tr -d '[:space:]')"
[[ "$count" == "1" ]] || { echo "FAIL: no committed row" >&2; exit 1; }
echo "PASS: liveness=200 readiness=503 order=503 with persisted row $order_id"
echo 'Preserve logs. Do not retry this order automatically.'
