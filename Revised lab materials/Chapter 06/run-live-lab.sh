#!/usr/bin/env bash
set -euo pipefail
umask 077

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
capture_root="${OUTPUT_ROOT:-$script_dir/captures}"
if [[ "$capture_root" != /* ]]; then
    capture_root="$PWD/$capture_root"
fi
cd -- "${LAB_DIR:-$script_dir/../Chapter 04}"
[[ -f validation/lab-scope.sh ]] || { echo 'Open the extracted Chapter 04 lab.' >&2; exit 1; }
BASE_URL=$(bash validation/lab-scope.sh --url orders-api postgres redis notification-worker)
export BASE_URL

mkdir -p -- "$capture_root"
capture=$(mktemp -d "$capture_root/runtime-XXXXXXXX")
printf 'Capture directory: %s\n' "$capture"
since=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
status_file="$capture/retrieval-status.tsv"
printf 'source\texit_status\n' > "$status_file"
printf 'Compose project: %s\nGateway: %s\nWindow starts: %s\n' \
    "$(docker compose config --format json | jq -er .name)" "$BASE_URL" "$since" > "$capture/context.txt"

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

printf 'request_id\thttp_status\n' > "$capture/responses.tsv"
for i in 1 2 3 4 5; do
    rid="filter-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
    printf '%s\n' "$rid" >> "$capture/request-ids.txt"
    status=$(curl -sS --max-time 20 -o "$capture/response-$i.json" -w '%{http_code}' \
        -X POST "$BASE_URL/orders" -H 'Content-Type: application/json' \
        -H "X-Request-ID: $rid" -d '{"product_id":"FILTER-TEST","quantity":1}')
    printf '%s\t%s\n' "$rid" "$status" >> "$capture/responses.tsv"
    [[ "$status" == 201 ]]
done
first=$(head -n 1 "$capture/request-ids.txt")
first_event=$(jq -er .event_id "$capture/response-1.json")

retrieve() {
    local service=$1 rc=0
    docker compose logs --no-color --no-log-prefix --since "$since" "$service" \
        > "$capture/$service.log" 2> "$capture/$service.stderr" || rc=$?
    printf '%s\t%s\n' "$service" "$rc" >> "$status_file"
    return "$rc"
}

retrieve orders-api
retrieve nginx
for attempt in $(seq 1 15); do
    retrieve notification-worker
    jq -Rc --arg rid "$first" --arg eid "$first_event" '
        fromjson? | objects | select(.request_id == $rid and
        .event_id == $eid and .event == "notification_processed")
    ' "$capture/notification-worker.log" > "$capture/selected-worker.jsonl"
    if [[ -s "$capture/selected-worker.jsonl" ]]; then
        break
    fi
    sleep 1
done
test -s "$capture/selected-worker.jsonl"

jq -Rc 'fromjson? | objects | select(.service == "orders-api")' \
    "$capture/orders-api.log" > "$capture/application-working.jsonl"
jq -Rr 'select((try (fromjson | type == "object" and .service == "orders-api")
    catch false) | not) | input_line_number' \
    "$capture/orders-api.log" > "$capture/excluded-line-numbers.txt"
jq -r --rawfile ids "$capture/request-ids.txt" '
    select(.request_id as $id | ($ids | split("\n") | map(select(length > 0)) | index($id)) != null) |
    select(.event == "request_completed") |
    [.request_id,.status,.duration_ms] | @tsv
' "$capture/application-working.jsonl" > "$capture/completions.tsv"
cut -f1 "$capture/completions.tsv" | sort > "$capture/completion-ids.sorted"
sort "$capture/request-ids.txt" | cmp - "$capture/completion-ids.sorted"
awk -F '\t' '$2 != 201 { bad=1 } END { exit bad }' "$capture/completions.tsv"
cut -f2 "$capture/completions.tsv" | sort -n | uniq -c > "$capture/completion-counts.txt"

jq -c --arg rid "$first" 'select(.request_id == $rid)' \
    "$capture/application-working.jsonl" > "$capture/selected-application.jsonl"
for event in order_received order_committed notification_published request_completed; do
    jq -es --arg event "$event" 'any(.[]; .event == $event)' "$capture/selected-application.jsonl" >/dev/null
done
jq -Rc --arg rid "$first" 'fromjson? | objects | select(.request_id == $rid)' \
    "$capture/nginx.log" > "$capture/selected-gateway.jsonl"
jq -es 'any(.[]; .status == 201 and .upstream_status == "201")' "$capture/selected-gateway.jsonl" >/dev/null
cat "$capture/completions.tsv" "$capture/completion-counts.txt"
