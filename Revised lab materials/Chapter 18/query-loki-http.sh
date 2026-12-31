#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -ne 2 || ! "$1" =~ ^[[:xdigit:]]{32}$ ]]; then
    echo "Usage: $0 RUN_ID OUTPUT_JSON (32 hex digits)" >&2
    exit 2
fi
RUN_ID="$1"
OUTPUT="$2"
START_NS=${LOKI_START_NS:-$(python3 -c 'import time; print(time.time_ns() - 900_000_000_000)')}
END_NS=${LOKI_END_NS:-$(python3 -c 'import time; print(time.time_ns())')}
QUERY="{environment=\"lab\",service=\"orders-api\",source=\"chapter-18\"} |= \"logging-$RUN_ID-\""
TEMP=$(mktemp -- "$OUTPUT.tmp.XXXXXX")
trap 'rm -f -- "$TEMP"' EXIT
curl -fsSG --noproxy '*' --connect-timeout 3 --max-time 15 \
    http://127.0.0.1:13100/loki/api/v1/query_range \
    --data-urlencode "query=$QUERY" \
    --data-urlencode "start=$START_NS" \
    --data-urlencode "end=$END_NS" \
    --data-urlencode "direction=forward" \
    --data-urlencode "limit=1000" > "$TEMP"
jq -e '.status == "success" and .data.resultType == "streams"' "$TEMP" >/dev/null
ln -- "$TEMP" "$OUTPUT"
