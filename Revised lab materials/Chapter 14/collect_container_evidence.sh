#!/usr/bin/env bash

set -u
set -o pipefail

umask 077

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 CONTAINER" >&2
    exit 2
fi

TARGET="$1"
[[ "$TARGET" != -* ]] || exit 2

CID=$(docker inspect \
    --type container \
    --format '{{.Id}}' \
    "$TARGET") || exit 2

ROOT="$HOME/reading-logs/container-captures"

mkdir -p "$ROOT" || exit 2

CAPTURE=$(mktemp -d \
    "$ROOT/container.XXXXXX") || exit 2

STATUS="$CAPTURE/collection-status.tsv"

printf 'source\texit_status\n' > "$STATUS"

FAILURES=0

capture() {
    local name="$1"
    shift

    "$@" > "$CAPTURE/$name.stdout" \
         2> "$CAPTURE/$name.stderr"

    local result=$?

    printf '%s\t%s\n' \
        "$name" "$result" >> "$STATUS"

    if [ "$result" -ne 0 ]; then
        FAILURES=$((FAILURES + 1))
    fi
}

printf '%s\n' "$CID" \
    > "$CAPTURE/container-id.txt"

date -u '+%Y-%m-%dT%H:%M:%SZ' \
    > "$CAPTURE/collection-start.txt"

capture docker-context docker context show

capture docker-version docker version

capture container-inspect \
    docker inspect --type container "$CID"

capture container-logs \
    docker logs --timestamps "$CID"

if RUNNING=$(docker inspect --format '{{.State.Running}}' "$CID"); then
    if [[ "$RUNNING" == true ]]; then
        capture container-processes docker top "$CID"
        capture container-stats docker stats --no-stream "$CID"
    else
        for probe in container-processes container-stats; do
            printf '%s\tunavailable\n' "$probe" >> "$STATUS"
            printf 'Container was stopped when live probes were selected.\n' > "$CAPTURE/$probe.stderr"
        done
    fi
else
    printf 'container-running-state\tfailed\n' >> "$STATUS"
    FAILURES=$((FAILURES + 1))
fi

capture container-changes \
    docker diff "$CID"

IMAGE_ID=$(docker inspect \
    --format '{{.Image}}' "$CID" 2>/dev/null)

if [ -n "$IMAGE_ID" ]; then
    capture image-inspect \
        docker image inspect "$IMAGE_ID"
else
    printf 'image-inspect\tunavailable\n' >> "$STATUS"
    FAILURES=$((FAILURES + 1))
fi

END=$(date -u '+%Y-%m-%dT%H:%M:%SZ')

capture container-events \
    docker events \
    --since 30m \
    --until "$END" \
    --filter type=container \
    --filter "container=$CID" \
    --format '{{json .}}'

date -u '+%Y-%m-%dT%H:%M:%SZ' \
    > "$CAPTURE/collection-end.txt"

(
    cd "$CAPTURE" || exit 1

    find . -maxdepth 1 -type f \
        ! -name SHA256SUMS -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
) || exit 2

printf 'Evidence directory: %s\n' "$CAPTURE"
printf 'Collection failures: %s\n' "$FAILURES"
printf 'Review collection-status.tsv for unavailable live probes.\n'

if [ "$FAILURES" -gt 0 ]; then
    exit 1
fi