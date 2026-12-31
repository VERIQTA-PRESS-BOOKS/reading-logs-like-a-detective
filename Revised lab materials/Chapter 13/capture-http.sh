#!/usr/bin/env bash
set -euo pipefail
umask 077
chapter=$(cd -- "$(dirname -- "$0")" && pwd -P)
cd "$chapter"
: "${COMPOSE_PROJECT_NAME:?Set the unique Chapter 13 project name}"
case "$COMPOSE_PROJECT_NAME" in
    veriqta-http13-*) ;;
    *) echo "Use a unique veriqta-http13-* project name." >&2; exit 2 ;;
esac
endpoint=${DOCKER_HOST:-$(docker context inspect --format '{{.Endpoints.docker.Host}}')}
case "$endpoint" in
    unix://*) ;;
    *) echo "Use an authorized local Unix Docker endpoint." >&2; exit 2 ;;
esac
compose=(docker compose -f "$chapter/compose.yaml")
gateway=$("${compose[@]}" ps -q gateway)
upstream=$("${compose[@]}" ps -q upstream)
[[ -n "$gateway" && -n "$upstream" ]] || { echo "Start both Chapter 13 services." >&2; exit 2; }
binding=$("${compose[@]}" port gateway 80)
[[ "$binding" =~ ^127\.0\.0\.1:[0-9]+$ ]] ||
    { echo "Expected a loopback gateway binding." >&2; exit 2; }
printf 'Docker endpoint: %s\nProject: %s\nGateway: %s\n' "$endpoint" "$COMPOSE_PROJECT_NAME" "$binding" >&2

mkdir -p captures
capture=$(mktemp -d captures/http13.XXXXXX)
printf 'Evidence directory: %s/%s\n' "$chapter" "$capture"
status="$capture/command-status.tsv"
printf 'source\texit_status\n' > "$status"
failed=0
record() {
    local name=$1 rc=0
    shift
    "$@" > "$capture/$name.stdout" 2> "$capture/$name.stderr" || rc=$?
    printf '%s\t%s\n' "$name" "$rc" >> "$status"
    if (( rc != 0 )); then failed=1; fi
}
record gateway "${compose[@]}" logs --no-color --no-log-prefix gateway
record upstream "${compose[@]}" logs --no-color --no-log-prefix upstream
record compose-state "${compose[@]}" ps -a
record nginx-config "${compose[@]}" exec -T gateway nginx -T
(
    cd "$capture"
    sha256sum ./*.stdout ./*.stderr command-status.tsv > SHA256SUMS
    sha256sum -c SHA256SUMS
)
if (( failed )); then echo "Some probes failed. Review command-status.tsv and stderr." >&2; exit 2; fi
