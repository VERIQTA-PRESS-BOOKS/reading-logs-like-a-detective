#!/usr/bin/env bash

set -euo pipefail

if [[ "${1:-}" != "--local-lab-only" ]]; then
    echo "Usage: $0 --local-lab-only" >&2
    exit 2
fi

echo "Use only on an authorized disposable Linux VM."

read -r -p "Type STORAGE12 to continue: " answer

[[ "$answer" == "STORAGE12" ]] || exit 1

for command in \
    sudo mkfs.ext4 mount umount mountpoint \
    findmnt truncate python3 df; do

    command -v "$command" >/dev/null
done

sudo -v

umask 077

BASE="$HOME/reading-logs/chapter-12/captures"

mkdir -p "$BASE"

CAPTURE=$(mktemp -d "$BASE/storage.XXXXXX")

WORK=$(mktemp -d /var/tmp/veriqta-storage12.XXXXXX)

IMAGE="$WORK/lab.img"
MOUNT="$WORK/mnt"

mkdir "$MOUNT"

cleanup() {
    if mountpoint -q "$MOUNT"; then
        if ! sudo umount "$MOUNT"; then
            echo "Unmount failed. Inspect: $WORK" >&2
            return 1
        fi
    fi

    rm -f -- "$IMAGE"

    rmdir -- "$MOUNT" "$WORK"
}

trap cleanup EXIT

truncate -s 32M "$IMAGE"

mkfs.ext4 -q -F -N 256 -m 0 "$IMAGE"

sudo mount \
    -o loop,nodev,nosuid,noexec \
    "$IMAGE" "$MOUNT"

mountpoint -q "$MOUNT"

sudo mkdir "$MOUNT/lab"

sudo chown "$(id -u):$(id -g)" "$MOUNT/lab"

df -h "$MOUNT" > "$CAPTURE/baseline-blocks.txt"

df -i "$MOUNT" > "$CAPTURE/baseline-inodes.txt"

python3 - "$MOUNT/lab" \
    > "$CAPTURE/inode-workload.jsonl" <<'PY'
import errno
import json
import sys
from pathlib import Path

directory = Path(sys.argv[1])

for index in range(1, 1025):
    path = directory / f"entry-{index:04d}"

    try:
        path.touch(exist_ok=False)

    except OSError as exc:
        print(json.dumps({
            "event": "file_creation_failed",
            "created": index - 1,
            "errno": exc.errno,
            "message": exc.strerror,
        }))

        sys.exit(0 if exc.errno == errno.ENOSPC else 1)

print(json.dumps({
    "event": "allocation_ceiling_reached",
    "created": 1024,
}))

sys.exit(1)
PY

df -h "$MOUNT" > "$CAPTURE/exhausted-blocks.txt"

df -i "$MOUNT" > "$CAPTURE/exhausted-inodes.txt"

find "$MOUNT/lab" \
    -maxdepth 1 \
    -type f \
    -name 'entry-*' \
    -delete

df -i "$MOUNT" > "$CAPTURE/recovered-inodes.txt"

python3 - "$MOUNT/lab" \
    > "$CAPTURE/block-workload.jsonl" <<'PY'
import errno
import json
import os
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "bounded-data.bin"

block = b"x" * (1024 * 1024)
completed = 0

try:
    with path.open("xb", buffering=0) as file:
        for _ in range(40):
            written = file.write(block)

            if written != len(block):
                stats = os.statvfs(path)
                free_bytes = stats.f_bavail * stats.f_frsize
                print(json.dumps({
                    "event": "short_write",
                    "completed_bytes": completed,
                    "bytes_written_this_call": written,
                    "available_bytes": free_bytes,
                }))
                sys.exit(0 if free_bytes < len(block) - written else 1)

            completed += written

        os.fsync(file.fileno())

except OSError as exc:
    print(json.dumps({
        "event": "write_failed",
        "completed_bytes": completed,
        "errno": exc.errno,
        "message": exc.strerror,
    }))

    sys.exit(0 if exc.errno == errno.ENOSPC else 1)

print(json.dumps({
    "event": "allocation_ceiling_reached",
    "completed_bytes": completed,
}))

sys.exit(1)
PY

df -h "$MOUNT" > "$CAPTURE/full-blocks.txt"

df -i "$MOUNT" > "$CAPTURE/full-inodes.txt"

(
    cd "$CAPTURE"

    find . -maxdepth 1 -type f \
        ! -name SHA256SUMS -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
)

echo "Evidence directory: $CAPTURE"