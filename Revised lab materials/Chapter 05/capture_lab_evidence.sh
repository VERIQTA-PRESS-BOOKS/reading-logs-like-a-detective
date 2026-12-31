#!/usr/bin/env bash

set -u
set -o pipefail
umask 077

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P) || exit 1
LAB_DIR="${LAB_DIR:-$SCRIPT_DIR/../Chapter 04}"
OUTPUT_ROOT="${OUTPUT_ROOT:-$SCRIPT_DIR/captures}"
if [[ "$OUTPUT_ROOT" != /* ]]; then
    OUTPUT_ROOT="$PWD/$OUTPUT_ROOT"
fi
SINCE="${1:-30m}"

if ! command -v docker >/dev/null 2>&1; then
    printf 'Docker is not installed.\n' >&2
    exit 1
fi

if ! cd "$LAB_DIR"; then
    printf 'Laboratory directory unavailable.\n' >&2
    exit 1
fi

if [[ ! -f validation/lab-scope.sh ]]; then
    printf 'Open the extracted Chapter 04 lab.\n' >&2
    exit 1
fi
source validation/lab-scope.sh
verify_lab_scope orders-api postgres redis notification-worker || exit 1

mkdir -p "$OUTPUT_ROOT" || exit 1

CASE_DIR=$(mktemp -d "$OUTPUT_ROOT/capture-XXXXXXXX") || exit 1

mkdir -p \
    "$CASE_DIR/raw" \
    "$CASE_DIR/metadata" || exit 1

STATUS_FILE="$CASE_DIR/metadata/collection-status.tsv"
ERROR_FILE="$CASE_DIR/metadata/retrieval-errors.log"

printf 'source\texit_status\n' > "$STATUS_FILE"
: > "$ERROR_FILE"

capture() {
    local name="$1"
    shift

    local rc

    printf '\n[%s]\n' "$name" >> "$ERROR_FILE" || return 1
    if "$@" > "$CASE_DIR/raw/$name" 2>> "$ERROR_FILE"; then
        rc=0
    else
        rc=$?
    fi

    printf '%s\t%s\n' "$name" "$rc" >> "$STATUS_FILE"
}

{
    printf 'Collection started: '
    date -u +'%Y-%m-%dT%H:%M:%SZ'
    printf 'Host: '
    hostname
    printf 'Docker context: '
    docker context show
    printf 'Docker endpoint: %s\n' "$LAB_DOCKER_ENDPOINT"
    printf 'Compose project: %s\n' "$LAB_PROJECT"
    printf 'Gateway: %s\n' "$BASE_URL"
    printf 'Requested lookback: %s\n' "$SINCE"
} > "$CASE_DIR/metadata/context.txt" 2>> "$ERROR_FILE"

capture compose-state.txt \
    docker compose ps -a

capture compose-services.txt \
    docker compose config --services

capture docker-version.txt \
    docker version

SERVICES=(
    nginx
    orders-api
    postgres
    redis
    notification-worker
)

for service in "${SERVICES[@]}"; do
    capture "${service}.log" \
        docker compose logs \
        --no-color \
        --timestamps \
        --since "$SINCE" \
        "$service"
done

printf 'Collection completed: ' \
    >> "$CASE_DIR/metadata/context.txt"

date -u +'%Y-%m-%dT%H:%M:%SZ' \
    >> "$CASE_DIR/metadata/context.txt"

(
    cd "$CASE_DIR" || exit 1

    find raw metadata -type f ! -path metadata/SHA256SUMS -print0 |
        sort -z |
        xargs -0 -r sha256sum \
        > metadata/SHA256SUMS
) || exit 1

printf 'Evidence directory: %s\n' "$CASE_DIR"
printf 'Review collection status:\n'

cat "$STATUS_FILE"

if awk -F '\t' 'NR > 1 && $2 != 0 {bad=1}
    END {exit !bad}' "$STATUS_FILE"; then

    printf 'WARNING: Some retrieval operations failed.\n' >&2
    exit 2
fi

printf 'Collection commands completed successfully.\n'
