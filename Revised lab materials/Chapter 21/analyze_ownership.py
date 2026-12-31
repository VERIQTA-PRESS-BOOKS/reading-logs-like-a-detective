
import json

from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent

source = ROOT / "working" / "balanced.jsonl"

owners = {}
completed = []
anomalies = []

peak = 0
acquisition_failures = 0


def parse_time(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


with source.open(encoding="utf-8") as stream:
    for line in stream:
        record = json.loads(line)["record"]

        event = record["event"]

        if event == "database_connection_acquired":
            connection = record["connection_id"]

            if connection in owners:
                anomalies.append(
                    f"Duplicate acquisition: {connection}"
                )
                continue

            owners[connection] = record
            peak = max(peak, len(owners))

        elif event == "database_connection_released":
            connection = record["connection_id"]

            acquired = owners.get(connection)

            if acquired is None:
                anomalies.append(
                    f"Release without acquisition: {connection}"
                )
                continue

            if (
                acquired["request_id"]
                != record["request_id"]
            ):
                anomalies.append(
                    f"Owner mismatch: {connection}"
                )
                continue

            duration = (
                parse_time(record["timestamp"])
                - parse_time(acquired["timestamp"])
            ).total_seconds()

            completed.append({
                "connection_id": connection,
                "request_id": record["request_id"],
                "ownership_ms": round(duration * 1000),
                "acquired_evidence": acquired["evidence_id"],
                "released_evidence": record["evidence_id"],
            })

            del owners[connection]

        elif event == "database_pool_acquire_timeout":
            acquisition_failures += 1

for item in completed:
    print(
        item["connection_id"],
        item["request_id"],
        item["ownership_ms"],
        "ms",
    )

print(f"Peak observed ownership: {peak}")
print(f"Completed ownership intervals: {len(completed)}")
print(f"Acquisition failures: {acquisition_failures}")
print(f"Unclosed ownership intervals: {len(owners)}")
print(f"Sequence anomalies: {len(anomalies)}")
