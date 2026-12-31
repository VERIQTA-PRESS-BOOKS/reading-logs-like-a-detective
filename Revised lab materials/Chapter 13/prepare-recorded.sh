#!/usr/bin/env bash
set -euo pipefail
umask 077
chapter=$(cd -- "$(dirname -- "$0")" && pwd -P)
mkdir -p "$chapter/recorded-runs"
run=$(mktemp -d "$chapter/recorded-runs/http13.XXXXXX")
printf 'Run directory: %s\n' "$run" >&2
cd "$run"
python3 "$chapter/generate_evidence.py" >&2
inputs=(gateway-access.jsonl gateway-error.log application.jsonl service-manager.log
    orders.csv client.jsonl gateway-config.txt incident-context.txt)
(
    cd evidence
    for name in "${inputs[@]}"; do
        [[ -f "$name" ]] || { printf 'Missing evidence: %s\n' "$name" >&2; exit 1; }
    done
    sha256sum "${inputs[@]}" > ../SHA256SUMS
    sha256sum -c ../SHA256SUMS >&2
)
mkdir working reports
cp -a evidence/. working/
printf '%s\n' "$run"
