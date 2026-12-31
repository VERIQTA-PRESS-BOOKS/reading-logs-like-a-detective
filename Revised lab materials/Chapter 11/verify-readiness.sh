#!/usr/bin/env bash

set -euo pipefail

UNIT="${1:?Provide a service unit}"
URL="${2:?Provide a readiness URL}"

for attempt in $(seq 1 15); do

    if systemctl is-active --quiet "$UNIT" &&
       curl --fail --silent --show-error \
            --max-time 3 "$URL" >/dev/null; then

        echo "Service and readiness checks passed."
        exit 0
    fi

    sleep 2

done

echo "Readiness verification failed." >&2
exit 1