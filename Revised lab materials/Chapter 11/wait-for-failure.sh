#!/usr/bin/env bash
set -euo pipefail

unit=veriqta-lab11.service
for attempt in $(seq 1 30); do
    if systemctl is-failed --quiet "$unit"; then
        systemctl show "$unit" -p ActiveState -p SubState -p Result -p ExecMainStatus
        exit 0
    fi
    sleep 1
done
printf 'The lab unit did not reach failed state. Inspect its status and journal.\n' >&2
exit 1
