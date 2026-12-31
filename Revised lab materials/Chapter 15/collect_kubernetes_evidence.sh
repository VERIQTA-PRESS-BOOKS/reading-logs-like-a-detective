#!/usr/bin/env bash

set -u
set -o pipefail

umask 077

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 CONTEXT NAMESPACE POD" >&2
    exit 2
fi

CONTEXT="$1"
NS="$2"
POD="$3"

K=(kubectl --context "$CONTEXT" --request-timeout=15s)

ROOT="$HOME/reading-logs/kubernetes-captures"

mkdir -p "$ROOT" || exit 2

CAPTURE=$(mktemp -d "$ROOT/pod.XXXXXX") || exit 2

STATUS="$CAPTURE/collection-status.tsv"

printf 'source\texit_status\n' > "$STATUS"

FAILURES=0

capture() {
    local name="$1"
    shift

    "$@" > "$CAPTURE/$name.stdout" \
         2> "$CAPTURE/$name.stderr"

    local result=$?

    printf '%s\t%s\n' \
        "$name" "$result" >> "$STATUS"

    if [ "$result" -ne 0 ]; then
        FAILURES=$((FAILURES + 1))
    fi
}

printf '%s\n' "$CONTEXT" > "$CAPTURE/context.txt"
printf '%s\n' "$NS" > "$CAPTURE/namespace.txt"
printf '%s\n' "$POD" > "$CAPTURE/pod-name.txt"

date -u '+%Y-%m-%dT%H:%M:%SZ' \
    > "$CAPTURE/collection-start.txt"

capture pod-initial \
    "${K[@]}" get pod "$POD" \
    -n "$NS" -o json

if ! jq -e '.metadata.uid' \
    "$CAPTURE/pod-initial.stdout" >/dev/null
then
    echo "Unable to establish Pod identity" >&2
    exit 2
fi

POD_UID=$(jq -r '.metadata.uid' \
    "$CAPTURE/pod-initial.stdout")

NODE=$(jq -r '.spec.nodeName // empty' \
    "$CAPTURE/pod-initial.stdout")

printf '%s\n' "$POD_UID" > "$CAPTURE/pod-uid.txt"

capture pod-description \
    "${K[@]}" describe pod "$POD" -n "$NS"

capture pod-events \
    "${K[@]}" get events -n "$NS" \
    --field-selector "involvedObject.uid=$POD_UID" \
    -o json

capture deployments \
    "${K[@]}" get deployments -n "$NS" -o json

capture replicasets \
    "${K[@]}" get replicasets -n "$NS" -o json

capture services \
    "${K[@]}" get services -n "$NS" -o json

capture endpointslices \
    "${K[@]}" get endpointslices -n "$NS" -o json

if [ -n "$NODE" ]; then
    capture node \
        "${K[@]}" get node "$NODE" -o json
fi

while IFS= read -r CONTAINER; do

    STATUS_JSON=$(jq -c --arg name "$CONTAINER" '
        [.status.containerStatuses[]?, .status.initContainerStatuses[]?,
         .status.ephemeralContainerStatuses[]?] |
        map(select(.name == $name)) | first // {}
    ' "$CAPTURE/pod-initial.stdout")
    if jq -e '(.state.running or .state.terminated or .lastState.terminated) != false'         <<<"$STATUS_JSON" >/dev/null; then
        capture "$CONTAINER-current" \
        "${K[@]}" logs "$POD" -n "$NS" \
        -c "$CONTAINER" --timestamps=true

    else
        printf '%s-current\tunavailable\n' "$CONTAINER" >> "$STATUS"
    fi

    if jq -e '.lastState.terminated != null' <<<"$STATUS_JSON" >/dev/null; then
        capture "$CONTAINER-previous" \
        "${K[@]}" logs "$POD" -n "$NS" \
        -c "$CONTAINER" \
        --previous --timestamps=true
    else
        printf '%s-previous\tunavailable\n' "$CONTAINER" >> "$STATUS"
    fi

done < <(
    jq -r '
        (
          .spec.containers[]?,
          .spec.initContainers[]?,
          .spec.ephemeralContainers[]?
        ) | .name
    ' "$CAPTURE/pod-initial.stdout"
)

capture pod-final \
    "${K[@]}" get pod "$POD" \
    -n "$NS" -o json

FINAL_UID=$(jq -r '.metadata.uid // empty' \
    "$CAPTURE/pod-final.stdout" 2>/dev/null)

if [ "$POD_UID" != "$FINAL_UID" ]; then
    echo "Pod identity changed or became unavailable" \
        > "$CAPTURE/identity-warning.txt"

    FAILURES=$((FAILURES + 1))
fi

date -u '+%Y-%m-%dT%H:%M:%SZ' \
    > "$CAPTURE/collection-end.txt"

(
    cd "$CAPTURE" || exit 1

    find . -maxdepth 1 -type f \
        ! -name SHA256SUMS -print0 |
        sort -z |
        xargs -0 sha256sum > SHA256SUMS
) || exit 2

printf 'Evidence directory: %s\n' "$CAPTURE"
printf 'Collection failures: %s\n' "$FAILURES"

if [ "$FAILURES" -gt 0 ]; then
    exit 1
fi
