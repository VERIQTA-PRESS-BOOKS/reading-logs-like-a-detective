
import argparse
import json

from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
WORKING = ROOT / "working"

ALLOWED_FIELDS = {
    "evidence_id",
    "timestamp",
    "environment",
    "service",
    "event",
    "level",
    "request_id",
    "connection_id",
    "configuration_version",
    "change_id",
    "setting",
    "previous_value",
    "new_value",
    "pool_in_use",
    "pool_capacity",
    "timeout_ms",
    "duration_ms",
    "delay_ms",
    "total_connections",
    "max_connections",
    "utilization_percent",
    "idle_in_transaction",
    "application_name",
    "outcome",
    "status",
    "order_id",
}

RELEVANT_EVENTS = {
    "database_connection_acquired",
    "database_connection_released",
    "transaction_started",
    "transaction_rolled_back",
    "inventory_request_started",
    "inventory_request_timeout",
    "database_pool_capacity_reached",
    "database_pool_capacity_observed",
    "database_pool_acquire_timeout",
    "configuration_applied",
    "configuration_restored",
    "request_received",
    "processing_delay_applied",
    "request_completed",
    "database_probe_completed",
    "connection_capacity_observed",
    "database_cpu_observed",
    "transaction_state_observed",
    "order_committed",
}


def parse_time(value):
    result = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if result.tzinfo is None:
        raise ValueError("Timezone is required")

    return result


def minimize(record):
    result = {}

    for key, value in record.items():
        if key not in ALLOWED_FIELDS:
            continue

        if isinstance(value, str):
            if len(value) > 256:
                raise ValueError(
                    f"Field exceeds limit: {key}"
                )

        elif not isinstance(
            value, (int, float, bool, type(None))
        ):
            raise ValueError(
                f"Unexpected field type: {key}"
            )

        result[key] = value

    return result


def matches(record, mode):
    if mode == "narrow":
        return (
            record["service"] == "orders-api"
            and record.get("level") == "ERROR"
            and record["event"]
            == "database_pool_acquire_timeout"
        )

    return record["event"] in RELEVANT_EVENTS


parser = argparse.ArgumentParser()

parser.add_argument(
    "--mode",
    choices=["narrow", "balanced"],
    required=True,
)

args = parser.parse_args()

start = parse_time("2025-11-12T09:41:00Z")
end = parse_time("2025-11-12T09:43:00Z")

selected = []
seen = set()
examined = 0

for path in sorted(EVIDENCE.glob("*.jsonl")):
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(
            source, start=1
        ):
            record = json.loads(line)
            examined += 1

            eid = record["evidence_id"]

            if eid in seen:
                raise ValueError(
                    f"Duplicate evidence ID: {eid}"
                )

            seen.add(eid)

            if record["environment"] != "production":
                continue

            timestamp = parse_time(
                record["timestamp"]
            )

            if not start <= timestamp < end:
                continue

            if not matches(record, args.mode):
                continue

            selected.append({
                "source_file": path.name,
                "source_line": line_number,
                "record": minimize(record),
            })

selected.sort(
    key=lambda item: (
        parse_time(item["record"]["timestamp"]),
        item["record"]["evidence_id"],
    )
)

output_path = WORKING / f"{args.mode}.jsonl"

with output_path.open(
    "x", encoding="utf-8"
) as output:
    for item in selected:
        output.write(
            json.dumps(item) + "\n"
        )

print(f"Retrieval mode: {args.mode}")
print(f"Records examined: {examined}")
print(f"Records selected: {len(selected)}")
print(f"Output: {output_path.name}")
