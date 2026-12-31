#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

if [[ "${1:-}" != "--local-lab-only" ]]; then
    echo "Usage: $0 --local-lab-only"
    exit 2
fi

source validation/lab-scope.sh
verify_lab_scope redis postgres orders-api notification-worker

RUN_ID=$(python3 -c \
  'import uuid; print(uuid.uuid4().hex)')

REQUEST_ID="redis-failure-$RUN_ID"
OUT="evidence/redis-failure-$RUN_ID"

RESTORE_REQUIRED=0

cleanup() {
    if [[ "$RESTORE_REQUIRED" == "1" ]]; then
        docker compose start redis || \
          echo "WARNING: Redis restoration failed" >&2
    fi
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

confirm_lab_action LOCAL || exit 2
mkdir -p "$OUT"

echo "[1/6] Verifying healthy baseline"
bash validation/smoke-test.sh

docker compose logs --no-color --timestamps \
    > "$OUT/baseline.log"

echo "[2/6] Stopping Redis"
RESTORE_REQUIRED=1
docker compose stop redis

date -u +%FT%TZ > "$OUT/stopped-at.txt"

echo "[3/6] Checking health boundaries"

LIVE=$(curl -sS --max-time 20 \
    -o "$OUT/liveness.json" \
    -w '%{http_code}' \
    "$BASE_URL/health/live")

READY=$(curl -sS --max-time 20 \
    -o "$OUT/readiness.json" \
    -w '%{http_code}' \
    "$BASE_URL/health/ready")

[[ "$LIVE" == "200" ]]
[[ "$READY" == "503" ]]

jq -e '
  .checks.postgres == "ok"
  and .checks.redis == "failed"
' "$OUT/readiness.json" >/dev/null

echo "[4/6] Submitting controlled failure request"

STATUS=$(curl -sS --max-time 20 \
    -D "$OUT/response-headers.txt" \
    -o "$OUT/response.json" \
    -w '%{http_code}' \
    -X POST "$BASE_URL/orders" \
    -H 'Content-Type: application/json' \
    -H "X-Request-ID: $REQUEST_ID" \
    -d '{"product_id":"REDIS-FAILURE","quantity":1}')

printf '%s\n' "$STATUS" > "$OUT/http-status.txt"

[[ "$STATUS" == "503" ]]

jq -e '.order_committed == true' \
    "$OUT/response.json" >/dev/null

ORDER_ID=$(jq -er '.order_id' "$OUT/response.json")

echo "[5/6] Verifying persisted order"

ROWS=$(docker compose exec -T postgres sh -c \
  'psql -X -At -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" -d "$POSTGRES_DB"' <<SQL
SELECT order_id, request_id FROM orders
WHERE request_id = '$REQUEST_ID';
SQL
)

printf '%s\n' "$ROWS" > "$OUT/database-row.txt"

[[ "$ROWS" == "$ORDER_ID|$REQUEST_ID" ]]

docker compose logs --no-color --timestamps \
    > "$OUT/failure.log"

docker compose ps -a > "$OUT/failure-state.txt"

echo "[6/6] Restoring Redis and testing recovery"

docker compose start redis
RESTORE_REQUIRED=0

RECOVERED=0

for attempt in $(seq 1 30); do
    if curl -fsS --max-time 15 \
        "$BASE_URL/health/ready" \
        > "$OUT/recovery-readiness.json"
    then
        RECOVERED=1
        break
    fi

    sleep 2
done

[[ "$RECOVERED" == "1" ]]

bash validation/smoke-test.sh |
    tee "$OUT/recovery-smoke-test.txt"

docker compose logs --no-color --timestamps \
    > "$OUT/recovery.log"

(
    cd "$OUT"
    sha256sum ./* > SHA256SUMS
)

echo "PASS: controlled failure verified"
echo "HTTP status: $STATUS"
echo "Committed order: $ORDER_ID"
echo "Evidence: $OUT"
echo "Earlier incomplete notification requires review."
