#!/usr/bin/env bash
set -euo pipefail
umask 077
chapter=$(cd -- "$(dirname -- "$0")" && pwd -P)
mkdir -p "$chapter/runs"
run=$(mktemp -d "$chapter/runs/security20.XXXXXX")
printf 'Run directory: %s\n' "$run" >&2
cp -- "$chapter/build_evidence.py" "$chapter/reconstruct_security_timeline.py" "$run/"
cd "$run"
python3 build_evidence.py >&2
(
    cd evidence
    for f in authentication authorization collector database network privilege runtime; do
        [[ -s "$f.jsonl" ]] || { echo "Missing source: $f.jsonl" >&2; exit 1; }
    done
    test -s context.json
    sha256sum -c SHA256SUMS >&2
)
mkdir working offline
cp -- evidence/*.jsonl evidence/context.json working/
cp -- "$chapter/kubernetes-audit.jsonl" offline/
printf '%s\n' "$run"
