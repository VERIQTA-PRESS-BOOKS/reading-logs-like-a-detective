#!/usr/bin/env bash
set -euo pipefail
umask 077

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
output_root="${OUTPUT_ROOT:-$script_dir/captures}"
if [[ "$output_root" != /* ]]; then
    output_root="$PWD/$output_root"
fi
cd -- "${LAB_DIR:-$script_dir/../Chapter 04}"
BASE_URL=$(bash validation/lab-scope.sh --url orders-api)
export BASE_URL

mkdir -p -- "$output_root"
capture=$(mktemp -d "$output_root/runtime-XXXXXXXX")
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

rid="timeline-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
since=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
printf '%s\n' "$rid" > "$capture/request-id.txt"
printf 'Gateway: %s\nWindow starts: %s\n' "$BASE_URL" "$since" > "$capture/context.txt"
http_status=$(curl -sS --max-time 20 -o "$capture/response.json" -w '%{http_code}' \
    -X POST "$BASE_URL/orders" -H 'Content-Type: application/json' \
    -H "X-Request-ID: $rid" -d '{"product_id":"TIMELINE-TEST","quantity":1}')
printf '%s\n' "$http_status" > "$capture/http-status.txt"
printf 'HTTP status: %s\n' "$http_status"
[[ "$http_status" == 201 ]]

retrieval_status=0
docker compose logs --no-color --no-log-prefix --timestamps --since "$since" orders-api \
    > "$capture/application-runtime.log" \
    2> "$capture/application-runtime.stderr" || retrieval_status=$?
printf '%s\n' "$retrieval_status" > "$capture/retrieval-status.txt"
(( retrieval_status == 0 ))

jq -Rc '
    capture("^(?<runtime_timestamp>\\S+)\\s+(?<payload>.*)$")? |
    .runtime_timestamp as $runtime |
    (.payload | fromjson?) | objects |
    select((.timestamp | type) == "string") |
    {runtime_timestamp:$runtime, application_timestamp:.timestamp, request_id, event, service}
' "$capture/application-runtime.log" > "$capture/timestamp-comparison.jsonl"
jq -Rr '
    def accepted:
        try (capture("^(?<runtime_timestamp>\\S+)\\s+(?<payload>.*)$") |
            (.payload | fromjson) | type == "object" and (.timestamp | type) == "string")
        catch false;
    select(([accepted] | any) | not) | input_line_number
' "$capture/application-runtime.log" > "$capture/excluded-line-numbers.txt"

jq -c --arg rid "$rid" 'select(.request_id == $rid)' \
    "$capture/timestamp-comparison.jsonl" > "$capture/selected.jsonl"
for event in order_received order_committed notification_published request_completed; do
    jq -es --arg event "$event" 'any(.[]; .event == $event)' "$capture/selected.jsonl" >/dev/null
done
cat "$capture/selected.jsonl"
