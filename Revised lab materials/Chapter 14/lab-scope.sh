#!/usr/bin/env bash
set -euo pipefail
chapter=$(cd -- "$(dirname -- "$0")" && pwd -P)
[[ "$PWD" == "$chapter" ]] || { echo "Run from the extracted Chapter 14 directory." >&2; exit 2; }
: "${COMPOSE_PROJECT_NAME:?Set a unique Chapter 14 Compose project name}"
[[ "$COMPOSE_PROJECT_NAME" == veriqta-ch14-* ]] ||
    { echo "Use a veriqta-ch14-* project name." >&2; exit 2; }
endpoint=${DOCKER_HOST:-$(docker context inspect --format '{{.Endpoints.docker.Host}}')}
[[ "$endpoint" == unix://* ]] ||
    { echo "Use the authorized local Docker Unix endpoint." >&2; exit 2; }
[[ ! -L storage && -d storage && "$(realpath -- storage)" == "$chapter/storage" ]] ||
    { echo "Expected the dedicated, nonsymlink storage directory." >&2; exit 2; }
compose=(docker compose -f "$chapter/compose.yaml")
cid=$("${compose[@]}" ps -a -q orders-api)
[[ "$cid" =~ ^[a-f0-9]{12,64}$ ]] ||
    { echo "Expected exactly one Chapter 14 orders-api container." >&2; exit 2; }
docker inspect --type container "$cid" |
    jq -e --arg path "$chapter/storage" --arg project "$COMPOSE_PROJECT_NAME" '
        .[0] | .Config.User == "10001:10001" and
        .Config.Labels["com.docker.compose.project"] == $project and
        any(.Mounts[]; .Type == "bind" and .Source == $path and
            .Destination == "/var/lib/orders" and .RW) and
        any(.HostConfig.PortBindings["8000/tcp"][];
            .HostIp == "127.0.0.1" and .HostPort == "8084")
    ' >/dev/null
printf 'Docker endpoint: %s\nProject: %s\nStorage: %s/storage\n' "$endpoint" "$COMPOSE_PROJECT_NAME" "$chapter" >&2
printf '%s\n' "$cid"
