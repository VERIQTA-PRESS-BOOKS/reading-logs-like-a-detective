#!/usr/bin/env bash

set -euo pipefail

if [[ "${1:-}" != "--local-lab-only" ]]; then
    echo "Usage: $0 --local-lab-only retain|bounded" >&2
    exit 2
fi

MODE="${2:-}"

case "$MODE" in
    retain|bounded) ;;
    *)
        echo "Invalid workload mode." >&2
        exit 2
        ;;
esac

echo "Use only on an authorized disposable Linux VM."

read -r -p "Type LAB12 to continue: " answer

[[ "$answer" == "LAB12" ]] || exit 1

[[ "$(ps -p 1 -o comm= | tr -d ' ')" == "systemd" ]]

[[ "$(stat -fc %T /sys/fs/cgroup)" == "cgroup2fs" ]]

grep -qw memory /sys/fs/cgroup/cgroup.controllers

[[ -x /usr/bin/python3 ]]
if ! command -v jq >/dev/null; then
    echo "Install jq before running this laboratory." >&2
    exit 2
fi

cd -- "$(dirname -- "$0")"

[[ -f memory_workload.py ]]

sudo -v

umask 077

BASE="$HOME/reading-logs/chapter-12/captures"

mkdir -p "$BASE"

DEST=$(mktemp -d "$BASE/memory-${MODE}.XXXXXX")

RUN_ID=$(cat /proc/sys/kernel/random/uuid)

UNIT="veriqta-lab12-${MODE}-${RUN_ID}.service"

APP_DIR=$(sudo mktemp -d /run/veriqta-lab12.XXXXXX)

cleanup() {
    sudo systemctl stop "$UNIT" >/dev/null 2>&1 || true

    sudo rm -f -- "$APP_DIR/memory_workload.py"

    sudo rmdir -- "$APP_DIR"
}

trap cleanup EXIT

sudo chmod 0755 "$APP_DIR"

sudo install \
    -o root -g root -m 0644 \
    memory_workload.py \
    "$APP_DIR/memory_workload.py"

START=$(date -u +'%Y-%m-%d %H:%M:%S UTC')

printf '%s\n' "$START" > "$DEST/start-time.txt"

printf '%s\n' "$UNIT" > "$DEST/unit.txt"

set +e

sudo systemd-run \
    --unit="$UNIT" \
    --wait \
    --property=Type=exec \
    --property=DynamicUser=yes \
    --property=MemoryAccounting=yes \
    --property=MemoryMax=96M \
    --property=MemorySwapMax=0 \
    --property=OOMPolicy=kill \
    --property=TasksMax=16 \
    --property=RuntimeMaxSec=30 \
    --property=TimeoutStopSec=5 \
    --property=Restart=no \
    --property=NoNewPrivileges=yes \
    --property=ProtectSystem=strict \
    --property=ProtectHome=yes \
    --property=PrivateTmp=yes \
    --property=StandardOutput=journal \
    --property=StandardError=journal \
    /usr/bin/python3 \
    "$APP_DIR/memory_workload.py" \
    --mode "$MODE" \
    > "$DEST/runner.stdout" \
    2> "$DEST/runner.stderr"

RUN_STATUS=$?

set -e

printf '%s\n' "$RUN_STATUS" > "$DEST/runner-status.txt"

set +e

sudo journalctl -u "$UNIT" \
    --since "$START" \
    --utc --no-pager -o json \
    > "$DEST/service.jsonl" \
    2> "$DEST/service.stderr"

SERVICE_STATUS=$?

sudo journalctl -k \
    --since "$START" \
    --utc --no-pager -o json \
    > "$DEST/kernel.jsonl" \
    2> "$DEST/kernel.stderr"

KERNEL_STATUS=$?

systemctl show "$UNIT" \
    -p ActiveState \
    -p SubState \
    -p Result \
    -p ExecMainCode \
    -p ExecMainStatus \
    -p MemoryPeak \
    -p MemoryMax \
    > "$DEST/unit-properties.txt" \
    2> "$DEST/unit-properties.stderr"

PROPERTIES_STATUS=$?

set -e

printf 'source\texit_status\nservice\t%s\nkernel\t%s\nproperties\t%s\n' \
    "$SERVICE_STATUS" \
    "$KERNEL_STATUS" \
    "$PROPERTIES_STATUS" \
    > "$DEST/collection-status.tsv"


OUTCOME=unexpected_workload_result

if (( SERVICE_STATUS != 0 || KERNEL_STATUS != 0 || PROPERTIES_STATUS != 0 )); then
    OUTCOME=incomplete_collection
elif [[ "$MODE" == bounded ]] && (( RUN_STATUS == 0 )) &&
    jq -e -s 'any(.[]; (try (.MESSAGE | fromjson) catch {}) |
        .event == "workload_completed" and .mode == "bounded" and
        .processed_mib == 160 and .checksum == 820)' "$DEST/service.jsonl" >/dev/null; then
    OUTCOME=bounded_completed
elif [[ "$MODE" == retain ]] && (( RUN_STATUS != 0 )); then
    PID=$(jq -r -s '[.[] | (try (.MESSAGE | fromjson) catch {}) |
        select(.event == "allocation_started") | .pid] | last // empty' "$DEST/service.jsonl")
    if [[ "$PID" =~ ^[0-9]+$ ]] &&
        jq -e -s --arg unit "$UNIT" --arg pid "$PID" 'any(.[]; .MESSAGE |
            contains("constraint=CONSTRAINT_MEMCG") and
            contains("/" + $unit + ",") and
            test("(^|,| )pid=" + $pid + "($|,| )"))' "$DEST/kernel.jsonl" >/dev/null; then
        OUTCOME=retained_oom_verified
    fi
fi
printf '%s\n' "$OUTCOME" > "$DEST/outcome.txt"

(
    cd "$DEST"
    find . -maxdepth 1 -type f ! -name SHA256SUMS -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
)

echo "Workload runner status: $RUN_STATUS"
echo "Outcome: $OUTCOME"
echo "Evidence directory: $DEST"
case "$OUTCOME" in
    bounded_completed|retained_oom_verified) exit 0 ;;
    incomplete_collection) exit 2 ;;
    *) exit 1 ;;
esac
