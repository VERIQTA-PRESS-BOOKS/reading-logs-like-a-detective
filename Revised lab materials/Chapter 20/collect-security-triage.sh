
#!/usr/bin/env bash

set -euo pipefail
umask 077

if [[ "${1:-}" != "--authorized-local-host" ]]; then
    echo "Usage:"
    echo "$0 --authorized-local-host"
    exit 1
fi

echo "Collect selected local security observations."
echo "Outputs may contain sensitive information."

read -r -p "Type COLLECT20 to continue: " confirm

[[ "$confirm" == "COLLECT20" ]] || exit 1

ROOT="$HOME/reading-logs/chapter-20/captures"

mkdir -p "$ROOT"

CAPTURE=$(mktemp -d "$ROOT/triage.XXXXXX")

mkdir "$CAPTURE/raw"
mkdir "$CAPTURE/metadata"

STATUS="$CAPTURE/metadata/commands.tsv"

printf 'name\tstatus\tstarted_utc\tended_utc\n' \
    > "$STATUS"

capture() {
    local name="$1"
    shift

    local started ended status

    started=$(date -u +%FT%TZ)

    if "$@" \
        > "$CAPTURE/raw/$name.stdout" \
        2> "$CAPTURE/raw/$name.stderr"
    then
        status=0
    else
        status=$?
    fi

    ended=$(date -u +%FT%TZ)

    printf '%s\t%s\t%s\t%s\n' \
        "$name" "$status" "$started" "$ended" \
        >> "$STATUS"
}

capture identity id

capture host uname -a

capture clock date -u --iso-8601=seconds

capture sessions who -a

capture login-history last -Fai

capture processes \
    ps -eo pid,ppid,user,lstart,comm --forest

capture listeners ss -lntu

capture connections ss -tnp state established

capture service-inventory \
    systemctl list-unit-files --type=service

capture timers \
    systemctl list-timers --all --no-pager

capture sudo-journal \
    journalctl SYSLOG_IDENTIFIER=sudo \
    --since "1 hour ago" \
    --utc --no-pager -o json

capture ssh-journal \
    journalctl -u ssh.service -u sshd.service \
    --since "1 hour ago" \
    --utc --no-pager -o json

capture audit-status auditctl -s

capture audit-rules auditctl -l

printf '%s\n' \
    "Operational triage only." \
    "Commands may have incomplete visibility." \
    "Collection does not establish host integrity." \
    "Empty output is not proof of absent activity." \
    > "$CAPTURE/metadata/limitations.txt"

(
    cd "$CAPTURE"

    find raw metadata -type f -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
)

echo "Capture directory: $CAPTURE"

if awk -F '\t' '
    NR > 1 && $2 != 0 {failed=1}
    END {exit !failed}
' "$STATUS"
then
    echo "One or more collection commands failed."
    echo "Review metadata/commands.tsv."
    exit 2
fi

echo "Collection completed."
