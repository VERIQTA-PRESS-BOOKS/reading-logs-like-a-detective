#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 || ! $2 =~ ^rld23-[a-z0-9-]+$ ]]; then
    printf 'Usage: bash %s CHAPTER_04_FOLDER rld23-PROJECT\n' "$0" >&2
    exit 2
fi

cd -- "$1"
export COMPOSE_PROJECT_NAME="$2"
unset BASE_URL
source validation/lab-scope.sh
verify_lab_scope notification-worker orders-api redis postgres
[[ "$LAB_PROJECT" == "$COMPOSE_PROJECT_NAME" ]]
confirm_lab_action RECOVERY23

bash validation/smoke-test.sh
capture=$(mktemp -d)
printf 'Exercise capture: %s\n' "$capture"
queue_depth() {
    docker compose exec -T redis redis-cli LLEN orders.notifications | tr -d '\r'
}

# Require an empty baseline because this exercise isolates three new orders.
for ((attempt = 0; attempt < 30; attempt++)); do
    [[ $(queue_depth) == 0 ]] && break
    sleep 1
done
[[ $(queue_depth) == 0 ]]
trap 'docker compose start notification-worker >/dev/null || true' EXIT
docker compose stop notification-worker

run_id=$(python3 -c 'import uuid; print(uuid.uuid4().hex)')
for number in 1 2 3; do
    request_id="recovery-$run_id-$number"
    status=$(curl --silent --show-error --max-time 20 --noproxy '*' \
        --output "$capture/order-$number.json" --write-out '%{http_code}' \
        -H 'Content-Type: application/json' -H "X-Request-ID: $request_id" \
        -d '{"product_id":"RECOVERY-TEST","quantity":1}' "$BASE_URL/orders")
    [[ "$status" == 201 ]]
    jq -e '.event_id | strings | length > 0' "$capture/order-$number.json" >/dev/null
done
[[ $(queue_depth) == 3 ]]
printf 'Queue depth with worker stopped: 3\n'

docker compose exec -T postgres sh -c \
    'exec psql -X -At -v ON_ERROR_STOP=1 -v prefix="$1" -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
    sh "recovery-$run_id-" > "$capture/durable-orders.txt" <<'SQL'
SELECT request_id FROM orders
WHERE left(request_id, length(:'prefix')) = :'prefix' ORDER BY request_id;
SQL
for number in 1 2 3; do
    grep -Fx "recovery-$run_id-$number" "$capture/durable-orders.txt"
done
[[ $(wc -l < "$capture/durable-orders.txt") -eq 3 ]]
docker compose start notification-worker

for ((attempt = 0; attempt < 30; attempt++)); do
    docker compose logs --no-color --no-log-prefix notification-worker |
        jq -Rc 'fromjson? | select(.event == "notification_processed")' > "$capture/processed.jsonl"
    found=0
    for number in 1 2 3; do
        event=$(jq -er '.event_id' "$capture/order-$number.json")
        if jq -es --arg event "$event" 'any(.event_id == $event)' "$capture/processed.jsonl" >/dev/null; then
            found=$((found + 1))
        fi
    done
    [[ "$found" == 3 && $(queue_depth) == 0 ]] && break
    sleep 1
done
[[ "$found" == 3 && $(queue_depth) == 0 ]]
printf 'Queue drained and all three event IDs processed.\n'
trap - EXIT
bash validation/smoke-test.sh
