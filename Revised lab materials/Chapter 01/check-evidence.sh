#!/usr/bin/env bash
# Verify the required Chapter 1 files before recording a local baseline.
set -eu
for file in application.log inventory-service.log nginx-access.log nginx-error.log service-context.txt; do
    if [ ! -f "evidence/$file" ]; then
        printf 'Missing Chapter 1 input: evidence/%s\n' "$file" >&2
        exit 1
    fi
done
count=0
for path in evidence/*; do
    [ -f "$path" ] || continue
    count=$((count + 1))
done
if [ "$count" -ne 5 ]; then
    printf 'Expected five files in evidence/ and found %s. Start with a clean extraction.\n' "$count" >&2
    exit 1
fi
printf 'All five Chapter 1 evidence files are present.\n'
