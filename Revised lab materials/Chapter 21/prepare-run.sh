#!/usr/bin/env bash
set -euo pipefail
home_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
run=$(mktemp -d "${TMPDIR:-/tmp}/reading-logs-21.XXXXXXXX")
cp "$home_dir"/*.py "$run/"
cp -R "$home_dir/reports" "$run/"
mkdir "$run/working"
cd "$run"
python3 build_evidence.py >&2
test "$(wc -l < evidence/SHA256SUMS)" -eq 6
(cd evidence && sha256sum -c SHA256SUMS >&2)
printf '%s\n' "$run"
