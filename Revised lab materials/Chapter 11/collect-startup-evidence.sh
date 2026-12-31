#!/usr/bin/env bash

set -uo pipefail

UNIT="veriqta-lab11.service"
LAB_USER="veriqta-lab11"
CONFIG="/etc/veriqta-lab11/config.json"

LABEL="${1:-capture}"
SINCE="${2:-15 minutes ago}"

if [[ ! "$LABEL" =~ ^[A-Za-z0-9_-]+$ ]]; then
    echo "Invalid capture label." >&2
    exit 2
fi

umask 077

BASE="$HOME/reading-logs/chapter-11/captures"

mkdir -p "$BASE" || exit 1

DEST=$(mktemp -d "$BASE/${LABEL}.XXXXXX") || exit 1

mkdir -p "$DEST/raw" "$DEST/metadata" || exit 1

STATUS="$DEST/metadata/command-status.tsv"

printf 'source\texit_status\n' > "$STATUS"

collection_failed=0

capture() {
    local name="$1"
    shift

    "$@" > "$DEST/raw/$name.txt" \
         2> "$DEST/raw/$name.stderr"

    local rc=$?

    printf '%s\t%s\n' "$name" "$rc" >> "$STATUS"

    if (( rc != 0 )); then
        collection_failed=1
    fi
}

capture clock date -u +'%Y-%m-%dT%H:%M:%SZ'

capture unit-definition \
    systemctl cat "$UNIT"

capture unit-properties \
    systemctl show "$UNIT" \
    -p ActiveState \
    -p SubState \
    -p Result \
    -p ExecMainCode \
    -p ExecMainStatus \
    -p MainPID \
    -p NRestarts \
    -p InvocationID \
    -p User \
    -p Group \
    -p WorkingDirectory \
    -p FragmentPath \
    -p DropInPaths

capture service-journal \
    sudo journalctl -u "$UNIT" \
    --since "$SINCE" \
    --utc --no-pager -o json

capture config-metadata \
    sudo stat "$CONFIG"

capture config-path \
    sudo namei -l "$CONFIG"

capture service-identity \
    id "$LAB_USER"

capture config-read-test \
    sudo -u "$LAB_USER" -- test -r "$CONFIG"

capture listeners \
    sudo ss -ltnp 'sport = :18081'

capture health-check \
    curl --fail --silent --show-error \
    --max-time 5 \
    http://127.0.0.1:18081/health

printf '%s\n' "$SINCE" \
    > "$DEST/metadata/journal-window.txt"

(
    cd "$DEST" || exit 1

    find raw metadata -type f -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
) || exit 1

printf 'Evidence directory: %s\n' "$DEST"

if (( collection_failed != 0 )); then
    echo "One or more commands returned nonzero."
    echo "Review command-status.tsv and stderr files."
    exit 2
fi

echo "All captured commands returned zero."