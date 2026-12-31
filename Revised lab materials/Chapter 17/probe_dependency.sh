
#!/usr/bin/env bash

set -u
umask 077

URL="${1:-}"
COUNT="${2:-10}"
INTERVAL="${3:-5}"

if [[ -z "$URL" ]]; then
    echo "Usage: $0 URL [count] [interval_seconds]" >&2
    exit 2
fi

if [[ ! "$COUNT" =~ ^[0-9]{1,3}$ ]] ||
   [[ ! "$INTERVAL" =~ ^[0-9]{1,3}$ ]]; then
    echo "Invalid count or interval" >&2
    exit 2
fi

COUNT=$((10#$COUNT))
INTERVAL=$((10#$INTERVAL))

if (( COUNT < 1 || COUNT > 100 ||
      INTERVAL < 1 || INTERVAL > 300 )); then
    echo "Count must be 1-100; interval 1-300" >&2
    exit 2
fi

CAPTURE=$(mktemp -d ./dependency-probe.XXXXXX) || exit 2

printf 'timestamp,attempt,remote_ip,http_code,dns_s,connect_s,tls_s,first_byte_s,total_s,curl_exit\n' \
    > "$CAPTURE/probes.csv"

for ((i=1; i<=COUNT; i++)); do
    timestamp=$(date -u +'%Y-%m-%dT%H:%M:%S.%3NZ')

    result=$(curl -sS \
        --connect-timeout 3 \
        --max-time 10 \
        -o /dev/null \
        -w '%{remote_ip},%{http_code},%{time_namelookup},%{time_connect},%{time_appconnect},%{time_starttransfer},%{time_total}' \
        -- "$URL" \
        2>"$CAPTURE/attempt-${i}.stderr")

    rc=$?

    printf '%s,%s,%s,%s\n' \
        "$timestamp" "$i" "$result" "$rc" \
        >> "$CAPTURE/probes.csv"

    if (( i < COUNT )); then
        sleep "$INTERVAL"
    fi
done

printf 'Evidence saved to %s\n' "$CAPTURE"
