#!/usr/bin/env bash
set -euo pipefail
get() { curl -fsS --noproxy '*' --connect-timeout 2 --max-time 3 "$1"; }
for attempt in $(seq 1 45); do
    if get http://127.0.0.1:19081/health >/dev/null 2>&1 &&
       get http://127.0.0.1:19082/health >/dev/null 2>&1 &&
       get http://127.0.0.1:19300/api/health >/dev/null 2>&1 &&
       get http://127.0.0.1:19686/api/services >/dev/null 2>&1 &&
       get http://127.0.0.1:19090/api/v1/query?query=up 2>/dev/null |
           jq -e '[.data.result[] | select(.metric.job == "defective" or .metric.job == "corrected") |
                     select(.value[1] == "1") | .metric.job] | unique | length == 2' >/dev/null; then
        echo 'Both application modes, both scrapes, Grafana and Jaeger are ready.'
        exit 0
    fi
    sleep 2
done
echo 'The stack did not meet its readiness checks. Inspect the selected Compose services.' >&2
exit 1
