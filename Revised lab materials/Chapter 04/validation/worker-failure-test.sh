#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${1:-}" != "--local-lab-only" ]]; then
    printf 'Usage: %s --local-lab-only\n' "$0" >&2
    exit 2
fi
source validation/lab-scope.sh
verify_lab_scope notification-worker postgres redis
confirm_lab_action LOCAL || exit 2
bash validation/smoke-test.sh
run_id=$(python3 -c 'import uuid; print(uuid.uuid4().hex)')
out="evidence/worker-failure-$run_id"
mkdir -p "$out"
restore=0
cleanup() {
    if [[ "$restore" == 1 ]]; then
        docker compose start notification-worker || printf 'Restore the notification worker manually.\n' >&2
    fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
restore=1
docker compose stop notification-worker
curl -fsS --max-time 20 "$BASE_URL/health/ready" > "$out/readiness.json"
jq -e '.status == "ready"' "$out/readiness.json" >/dev/null
queue_length() {
    docker compose exec -T redis redis-cli --raw LLEN orders.notifications | tr -d '\r'
}
before=$(queue_length)
printf 'request_id\torder_id\tevent_id\n' > "$out/ids.tsv"
for n in 1 2 3; do
    request="worker-test-$run_id-$n"
    status=$(curl -sS --max-time 20 -o "$out/order-$n.json" -w '%{http_code}' \
        -X POST "$BASE_URL/orders" -H 'Content-Type: application/json' -H "X-Request-ID: $request" \
        -d '{"product_id":"WORKER-TEST","quantity":1}')
    [[ "$status" == 201 ]]
    order=$(jq -er '.order_id' "$out/order-$n.json")
    event=$(jq -er '.event_id' "$out/order-$n.json")
    row=$(docker compose exec -T postgres sh -c \
        'psql -X -At -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' <<SQL
SELECT order_id FROM orders WHERE request_id = '$request';
SQL
    )
    [[ "$row" == "$order" ]]
    printf '%s\t%s\t%s\n' "$request" "$order" "$event" >> "$out/ids.tsv"
done
after=$(queue_length)
[[ "$after" -eq "$((before+3))" ]]
printf 'Queue before: %s\nQueue after: %s\n' "$before" "$after" | tee "$out/queue.txt"
docker compose start notification-worker
restore=0
for n in 1 2 3; do
    event=$(jq -er '.event_id' "$out/order-$n.json")
    found=0
    for attempt in $(seq 1 30); do
        docker compose logs --no-color --no-log-prefix notification-worker > "$out/worker.log"
        if jq -R -e -s --arg event "$event" '
            split("\n") | map(try fromjson catch empty) |
            any(.event == "notification_processed" and .event_id == $event)
        ' "$out/worker.log" >/dev/null; then
            found=1
            break
        fi
        sleep 1
    done
    [[ "$found" == 1 ]]
done
printf 'PASS: three persisted orders and three processed event IDs verified.\nEvidence: %s\n' "$out"
