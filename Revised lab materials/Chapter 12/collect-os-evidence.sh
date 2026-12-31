#!/usr/bin/env bash

set -uo pipefail

UNIT="${1:?Provide a service unit}"

SINCE="${2:-15 minutes ago}"

if [[ ! "$UNIT" =~ ^[A-Za-z0-9_.@-]+\.service$ ]]; then
    echo "Unsupported service name." >&2
    exit 2
fi

umask 077

BASE="$HOME/reading-logs/chapter-12/captures"

mkdir -p "$BASE" || exit 1

DEST=$(mktemp -d "$BASE/os-evidence.XXXXXX") || exit 1

mkdir -p "$DEST/raw" "$DEST/metadata" || exit 1

STATUS="$DEST/metadata/command-status.tsv"

printf 'source\texit_status\n' > "$STATUS"

failed=0

capture() {
    local name="$1"
    shift

    "$@" > "$DEST/raw/$name.txt" \
         2> "$DEST/raw/$name.stderr"

    local rc=$?

    printf '%s\t%s\n' "$name" "$rc" >> "$STATUS"

    if (( rc != 0 )); then
        failed=1
    fi
}

capture collected-at date -u +'%Y-%m-%dT%H:%M:%SZ'

capture hostname hostname

capture kernel-version uname -a

capture boot-id cat /proc/sys/kernel/random/boot_id

capture kernel-journal \
    sudo journalctl -k \
    --since "$SINCE" \
    --utc --no-pager -o json

capture service-journal \
    sudo journalctl -u "$UNIT" \
    --since "$SINCE" \
    --utc --no-pager -o json

capture service-properties \
    systemctl show "$UNIT" \
    -p ActiveState \
    -p SubState \
    -p Result \
    -p MainPID \
    -p ExecMainCode \
    -p ExecMainStatus \
    -p ControlGroup \
    -p MemoryCurrent \
    -p MemoryMax \
    -p TasksCurrent \
    -p TasksMax \
    -p LimitNOFILE

capture host-memory free -b

capture meminfo cat /proc/meminfo

capture vmstat vmstat 1 5

capture filesystems df -hT

capture inodes df -i

capture processes \
    ps -eo pid,ppid,user,stat,comm,rss,vsz,nlwp

capture cgroup-path \
    systemctl show "$UNIT" \
    -p ControlGroup --value

CG=$(cat "$DEST/raw/cgroup-path.txt")

if [[ "$CG" == /* && "$CG" != "/" ]]; then

    for file in \
        memory.current memory.max \
        memory.high memory.events \
        memory.stat memory.swap.current \
        memory.swap.max cpu.max cpu.stat \
        pids.current pids.max pids.events \
        memory.pressure cpu.pressure io.pressure; do

        path="/sys/fs/cgroup$CG/$file"

        if [[ -e "$path" ]]; then
            capture "cgroup-$file" sudo cat "$path"
        else
            printf 'cgroup-%s\tunavailable\n' \
                "$file" >> "$STATUS"
        fi
    done

else
    printf 'cgroup\tunavailable\n' >> "$STATUS"
fi

for resource in cpu memory io; do

    path="/proc/pressure/$resource"

    if [[ -e "$path" ]]; then
        capture "host-pressure-$resource" cat "$path"
    else
        printf 'host-pressure-%s\tunavailable\n' \
            "$resource" >> "$STATUS"
    fi

done

printf '%s\n' "$UNIT" > "$DEST/metadata/unit.txt"

printf '%s\n' "$SINCE" > "$DEST/metadata/journal-window.txt"

(
    cd "$DEST" || exit 1

    find raw metadata -type f -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
) || exit 1

echo "Evidence directory: $DEST"

if (( failed != 0 )); then
    echo "One or more collection commands failed." >&2
    exit 2
fi

if grep -qxF "$(printf 'cgroup\tunavailable')" "$STATUS"; then
    echo "Live cgroup unavailable. Review the preserved journal and command statuses." >&2
else
    echo "Review unavailable sources and collection limitations."
fi