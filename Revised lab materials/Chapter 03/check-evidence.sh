#!/usr/bin/env bash
# Verify the required Chapter 3 files before recording a local baseline.
set -eu
for file in application.jsonl context.txt database.jsonl deployment.jsonl gateway.jsonl network.jsonl orders_handler.py; do
    if [ ! -f "evidence/$file" ]; then
        printf 'Missing Chapter 3 input: evidence/%s\n' "$file" >&2
        exit 1
    fi
done
count=0
for path in evidence/*; do
    [ -f "$path" ] || continue
    count=$((count + 1))
done
if [ "$count" -ne 7 ]; then
    printf 'Expected seven files in evidence/ and found %s. Start with a clean extraction.\n' "$count" >&2
    exit 1
fi
printf 'All seven Chapter 3 evidence files are present.\n'
