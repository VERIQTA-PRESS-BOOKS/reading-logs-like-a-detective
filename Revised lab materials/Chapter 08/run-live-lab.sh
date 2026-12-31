#!/usr/bin/env bash
set -euo pipefail
umask 077

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
output_root="${OUTPUT_ROOT:-$script_dir/captures}"
if [[ "$output_root" != /* ]]; then
    output_root="$PWD/$output_root"
fi
cd -- "${LAB_DIR:-$script_dir/../Chapter 04}"
BASE_URL=$(bash validation/lab-scope.sh --url orders-api postgres redis notification-worker)
mkdir -p -- "$output_root"
capture=$(mktemp -d "$output_root/live-XXXXXXXX")
printf 'Capture directory: %s\n' "$capture"
finish() {
    local rc=$?
    trap - EXIT
    if ! (cd "$capture" && find . -type f ! -name SHA256SUMS -print0 |
        sort -z | xargs -0 -r sha256sum > SHA256SUMS); then
        rc=1
    fi
    printf 'Review and verify the capture in %s\n' "$capture"
    exit "$rc"
}
trap finish EXIT

curl -fsS "$BASE_URL/health/ready" > "$capture/readiness.json"
since=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
rid="ch08-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
printf 'Gateway: %s\nWindow starts: %s\n' "$BASE_URL" "$since" > "$capture/context.txt"
printf '%s\n' "$rid" > "$capture/request-id.txt"
status=$(curl -sS --max-time 20 -D "$capture/response.headers" -o "$capture/response.json" -w '%{http_code}' \
    -X POST "$BASE_URL/orders" -H 'Content-Type: application/json' -H "X-Request-ID: $rid" \
    -d '{"product_id":"CH08-TEST","quantity":1}')
printf '%s\n' "$status" > "$capture/http-status.txt"
[[ "$status" == 201 ]]
oid=$(jq -er '.order_id | strings | select(length > 0)' "$capture/response.json")
eid=$(jq -er '.event_id | strings | select(length > 0)' "$capture/response.json")
printf '%s\n' "$oid" > "$capture/order-id.txt"
printf '%s\n' "$eid" > "$capture/event-id.txt"

printf 'source\texit_status\n' > "$capture/retrieval-status.tsv"
collect() {
    local service=$1 label=$2 rc=0
    docker compose logs --no-color --no-log-prefix --since "$since" "$service" \
        > "$capture/$label.log" 2> "$capture/$label.stderr" || rc=$?
    printf '%s\t%s\n' "$label" "$rc" >> "$capture/retrieval-status.tsv"
    return "$rc"
}
for service in nginx orders-api notification-worker; do
    collect "$service" "$service"
done
for service in nginx orders-api; do
    jq -Rc --arg rid "$rid" 'fromjson? | objects | select(.request_id==$rid)' \
        "$capture/$service.log" > "$capture/$service-selected.jsonl"
done
jq -es 'any(.[]; .status==201 and .upstream_status=="201")' "$capture/nginx-selected.jsonl" >/dev/null
jq -es --arg oid "$oid" --arg eid "$eid" '
    any(.[]; .event=="order_received") and
    any(.[]; .event=="order_committed" and .order_id==$oid) and
    any(.[]; .event=="notification_published" and .event_id==$eid) and
    any(.[]; .event=="request_completed" and .status==201)
' "$capture/orders-api-selected.jsonl" >/dev/null

docker compose exec -T postgres sh -c '
    exec psql -X -At -v ON_ERROR_STOP=1 -v "rid=$1" -U "$POSTGRES_USER" -d "$POSTGRES_DB"
' sh "$rid" <<'SQL' > "$capture/database-query.txt"
SELECT order_id, request_id, product_id, quantity FROM orders WHERE request_id = :'rid';
SQL
[[ "$(cat "$capture/database-query.txt")" == "$oid|$rid|CH08-TEST|1" ]]

select_worker() {
    jq -Rc --arg eid "$eid" 'fromjson? | objects | select(.event_id==$eid)' \
        "$capture/$1.log" > "$capture/worker-selected.jsonl"
}
worker_complete() {
    jq -es --arg oid "$oid" '
        any(.[]; .event=="notification_received" and .order_id==$oid) and
        any(.[]; .event=="notification_processed" and .order_id==$oid)
    ' "$capture/worker-selected.jsonl" >/dev/null
}
select_worker notification-worker
for attempt in $(seq 1 15); do
    if worker_complete; then break; fi
    sleep 1
    collect notification-worker "worker-followup-$attempt"
    select_worker "worker-followup-$attempt"
done
worker_complete
docker compose exec -T redis redis-cli LLEN orders.notifications > "$capture/redis-length.txt"
printf 'HTTP %s. Order %s. Event %s.\n' "$status" "$oid" "$eid"
