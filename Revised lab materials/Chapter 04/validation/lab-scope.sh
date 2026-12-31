#!/usr/bin/env bash

lab_scope_error() {
    printf 'Lab scope check failed: %s\n' "$*" >&2
    return 1
}

verify_lab_scope() {
    local context endpoint config gateway container labels expected_files service
    local -a services=("$@")
    context=$(docker context show) || return 1
    if [[ -n "${DOCKER_CONTEXT:-}" || -z "${DOCKER_HOST:-}" ]]; then
        endpoint=$(docker context inspect "$context" --format '{{.Endpoints.docker.Host}}') || return 1
    else
        endpoint=$DOCKER_HOST
    fi
    if [[ "$endpoint" != unix:///* ]]; then
        lab_scope_error "expected a local Unix-socket Docker endpoint"
        return 1
    fi

    config=$(docker compose config --format json) || return 1
    LAB_PROJECT=$(jq -er '.name | select(type == "string" and length > 0)' <<< "$config") || return 1
    if ! jq -e '(.services | keys) == ["nginx","notification-worker","orders-api","postgres","redis"]
        and (.volumes | keys) == ["postgres-data"]' <<< "$config" >/dev/null; then
        lab_scope_error "the five services or the PostgreSQL volume differ from the chapter configuration"
        return 1
    fi
    expected_files="$(pwd -P)/compose.yaml"
    for service in nginx "${services[@]}"; do
        container=$(docker compose ps --all --quiet "$service") || return 1
        if [[ -z "$container" || "$container" == *$'\n'* ]]; then
            lab_scope_error "expected one container for $service"
            return 1
        fi
        labels=$(docker inspect --format '{{json .Config.Labels}}' "$container") || return 1
        if ! jq -e --arg project "$LAB_PROJECT" --arg dir "$(pwd -P)" --arg files "$expected_files" --arg service "$service" '
            ."com.docker.compose.project" == $project
            and ."com.docker.compose.project.working_dir" == $dir
            and ."com.docker.compose.project.config_files" == $files
            and ."com.docker.compose.service" == $service
        ' <<< "$labels" >/dev/null; then
            lab_scope_error "$service does not belong to this lab folder and Compose project"
            return 1
        fi
    done
    gateway=$(docker compose port nginx 80) || return 1
    if ! [[ "$gateway" =~ ^127\.0\.0\.1:[0-9]+$ ]]; then
        lab_scope_error "expected one published IPv4 loopback port for nginx"
        return 1
    fi
    if [[ -n "${BASE_URL:-}" && "${BASE_URL%/}" != "http://$gateway" ]]; then
        lab_scope_error "BASE_URL does not match this project's published nginx port"
        return 1
    fi
    LAB_DOCKER_ENDPOINT=$endpoint
    BASE_URL="http://$gateway"
    export BASE_URL
    printf 'Docker endpoint: %s\nCompose project: %s\nLab URL: %s\n' "$endpoint" "$LAB_PROJECT" "$BASE_URL" >&2
}

confirm_lab_action() {
    local action=$1 confirmation
    printf 'Type %s %s to continue: ' "$action" "$LAB_PROJECT" >&2
    read -r confirmation || return 2
    [[ "$confirmation" == "$action $LAB_PROJECT" ]]
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    set -euo pipefail
    cd "$(dirname "$0")/.."
    if [[ "${1:-}" == "--url" ]]; then
        shift
        verify_lab_scope "$@"
        printf '%s\n' "$BASE_URL"
    else
        verify_lab_scope "$@"
    fi
fi
