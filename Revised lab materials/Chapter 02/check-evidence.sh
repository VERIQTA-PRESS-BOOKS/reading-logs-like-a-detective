#!/usr/bin/env bash
# Verify the required Chapter 2 files before recording a local baseline.
set -eu
for file in application.jsonl collected.jsonl collection-manifest.txt pipeline-context.txt; do
    if [ ! -f "evidence/$file" ]; then
        printf 'Missing Chapter 2 input: evidence/%s\n' "$file" >&2
        exit 1
    fi
done
count=0
for path in evidence/*; do
    [ -f "$path" ] || continue
    count=$((count + 1))
done
if [ "$count" -ne 4 ]; then
    printf 'Expected four files in evidence/ and found %s. Start with a clean extraction.\n' "$count" >&2
    exit 1
fi
printf 'All four Chapter 2 evidence files are present.\n'
