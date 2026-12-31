
#!/usr/bin/env bash

set -euo pipefail
umask 077

WORK=$(cd -- "$(dirname -- "$0")" && pwd -P)
LAB=$(cd -- "$WORK/../Chapter 04" && pwd -P)

if [[ "${1:-}" != "--local-lab-only" ]]; then
    echo "Use only with the Chapter 4 local lab." >&2
    exit 2
fi

cd "$LAB"
BASE_URL=$(bash validation/lab-scope.sh --url)
export BASE_URL

API_ID=$(docker compose ps -q orders-api) || exit 2

if [[ -z "$API_ID" ]]; then
    echo "Orders API is not running" >&2
    exit 2
fi

IMAGE=$(docker inspect "$API_ID" --format '{{.Image}}')
NETWORK_COUNT=$(docker inspect "$API_ID" \
    --format '{{len .NetworkSettings.Networks}}') || exit 2

if [[ "$NETWORK_COUNT" != "1" ]]; then
    echo "Expected one laboratory network" >&2
    exit 2
fi

NETWORK=$(docker inspect "$API_ID" \
    --format '{{range $n,$v := .NetworkSettings.Networks}}{{$n}}{{end}}') || exit 2

API_IP=$(docker inspect "$API_ID" \
    --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}') || exit 2

if [[ -z "$NETWORK" || -z "$API_IP" ]]; then
    echo "Missing laboratory network or address" >&2
    exit 2
fi

CAPTURE=$(mktemp -d "$WORK/network-evidence.XXXXXX") || exit 2

printf 'test\texit_code\n' > "$CAPTURE/status.tsv"

capture() {
    local name="$1"
    shift

    local rc=0
    "$@" > "$CAPTURE/$name.stdout" \
         2> "$CAPTURE/$name.stderr" || rc=$?

    printf '%s\t%s\n' "$name" "$rc" \
        >> "$CAPTURE/status.tsv"
}

probe() {
    local network="$1"
    local host="$2"

    timeout 30s docker run --rm \
        --network "$network" \
        -i \
        "$IMAGE" \
        python - "$host" \
        < "$WORK/dependency_probe.py"
}

capture context docker context show

capture baseline docker compose ps -a

capture connected_name probe "$NETWORK" orders-api

capture isolated_name probe none orders-api

capture isolated_ip probe none "$API_IP"

capture recovery probe "$NETWORK" orders-api

capture final_state docker compose ps -a

date -u --iso-8601=seconds \
    > "$CAPTURE/collection-completed.txt"

(
    cd "$CAPTURE" || exit 1

    find . -maxdepth 1 -type f \
        ! -name SHA256SUMS \
        -print0 |
    sort -z |
    xargs -0 sha256sum > SHA256SUMS
) || exit 2

printf 'Evidence saved to %s\n' "$CAPTURE"

expect() {
    local name=$1 status=$2 event=${3:-}
    grep -qxF "$(printf '%s\t%s' "$name" "$status")" "$CAPTURE/status.tsv" || return 1
    if [[ -n "$event" ]]; then
        jq -e -s --arg event "$event" 'any(.[]; .event == $event)' \
            "$CAPTURE/$name.stdout" >/dev/null
    fi
}

if ! expect context 0 || ! expect baseline 0 || ! expect final_state 0 ||
   ! expect connected_name 0 http_response_received ||
   ! expect isolated_name 2 resolution_failed ||
   ! expect isolated_ip 3 connection_failed ||
   ! expect recovery 0 http_response_received; then
    echo "Unexpected test result. Inspect status.tsv and the retained streams." >&2
    exit 1
fi
