#!/usr/bin/env bash
set -euo pipefail
umask 077

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
inputs=(application.jsonl clock-offsets.json context.txt database.jsonl gateway.jsonl)
for name in "${inputs[@]}"; do
    [[ -f "evidence/$name" ]] || { printf 'Missing evidence/%s\n' "$name" >&2; exit 1; }
done
run=$(mktemp -d ./timeline-XXXXXXXX)
printf 'Investigation directory: %s\n' "$run"
lab_dir=$PWD
(
    cd "$run"
    mkdir working
    paths=()
    for name in "${inputs[@]}"; do
        paths+=("../evidence/$name")
    done
    sha256sum "${paths[@]}" > evidence.sha256
    cp -p -- "${paths[@]}" working/
    sha256sum -c evidence.sha256
    wc -l working/*.jsonl
    for req in req-7001 req-7002; do
        jq -c --arg rid "$req" 'select(.request_id == $rid)' \
            working/{gateway,application,database}.jsonl > "$req-raw.jsonl"
        python3 "$lab_dir/reconstruct_timeline.py" working/{gateway,application,database}.jsonl \
            --calibration working/clock-offsets.json --request "$req" \
            --output "$req-reconstructed.jsonl" --rejected "$req-rejected.jsonl"
        jq -r '[.estimated_timestamp,.record.service,.record.event,.uncertainty_ms] | @tsv' \
            "$req-reconstructed.jsonl" | LC_ALL=C sort -s -k1,1 > "$req-timeline.tsv"
    done
    sha256sum -c evidence.sha256
)
