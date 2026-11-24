#!/usr/bin/env python3
"""Compare field sets, instance identity and reported timestamps."""
import json
from pathlib import Path

work=Path(__file__).resolve().parent/"working"
def load(name):
    with (work/name).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
source=load("application.jsonl")
collected=load("collected.jsonl")
print("application",sorted(source[0]))
print("collected",sorted(collected[0]))
for r in source: print(r["request_id"],r["instance"])
s=next(r for r in source if r["message"]=="inventory request timed out")
c=next(r for r in collected if r["message"]=="inventory request timed out")
print("Source event timestamp:",s["timestamp"])
print("Collector observation timestamp:",c["observed_timestamp"])
