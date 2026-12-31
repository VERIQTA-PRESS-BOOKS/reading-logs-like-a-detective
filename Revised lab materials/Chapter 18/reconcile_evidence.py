
import argparse
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def parse_time(value):
    timestamp = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp has no timezone")

    return timestamp


def load_records(path, require_ingestion=False):
    records = {}
    duplicates = Counter()
    rejected = 0

    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            try:
                record = json.loads(line)
                event_id = record["event_id"]

                if not isinstance(event_id, str):
                    raise ValueError("Invalid event identifier")

                if not event_id.strip():
                    raise ValueError("Empty event identifier")

                parse_time(record["timestamp"])

                if require_ingestion:
                    parse_time(record["ingested_at"])

            except (
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
            ) as exc:
                rejected += 1

                print(
                    f"{path}:{line_number}: {exc}",
                    file=sys.stderr,
                )
                continue

            if event_id in records:
                duplicates[event_id] += 1
                continue

            records[event_id] = record

    return records, duplicates, rejected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("central", type=Path)
    args = parser.parse_args()

    try:
        source, source_dupes, source_rejected = (
            load_records(args.source)
        )

        central, central_dupes, central_rejected = (
            load_records(
                args.central,
                require_ingestion=True,
            )
        )

    except (OSError, UnicodeError) as exc:
        print(f"Evidence read failure: {exc}", file=sys.stderr)
        return 2

    source_ids = set(source)
    central_ids = set(central)

    matched = source_ids & central_ids
    missing = source_ids - central_ids
    unexpected = central_ids - source_ids

    print("Evidence reconciliation")
    print("-----------------------")
    print(f"Source unique events: {len(source_ids)}")
    print(f"Central unique events: {len(central_ids)}")
    print(f"Matched events: {len(matched)}")
    print(f"Missing events: {len(missing)}")
    print(f"Unexpected events: {len(unexpected)}")
    print(f"Source duplicates: {sum(source_dupes.values())}")
    print(f"Central duplicates: {sum(central_dupes.values())}")
    print(f"Rejected source records: {source_rejected}")
    print(f"Rejected central records: {central_rejected}")

    if source_ids:
        coverage = 100 * len(matched) / len(source_ids)
        print(f"Selected evidence coverage: {coverage:.2f}%")

    print("\nMissing identifiers:")

    for event_id in sorted(missing):
        record = source[event_id]

        print(
            f"  {event_id} "
            f"request={record.get('request_id', 'unknown')} "
            f"event={record.get('event', 'unknown')}"
        )

    print("\nIngestion delays:")

    mismatches = 0

    for event_id in sorted(matched):
        source_time = parse_time(
            source[event_id]["timestamp"]
        )

        central_time = parse_time(
            central[event_id]["timestamp"]
        )

        ingestion_time = parse_time(
            central[event_id]["ingested_at"]
        )

        if source_time != central_time:
            mismatches += 1
            print(f"  {event_id}: event timestamp mismatch")

        delay = (
            ingestion_time - source_time
        ).total_seconds()

        print(f"  {event_id}: {delay:.3f}s")

    print(f"\nTimestamp mismatches: {mismatches}")

    if (
        not source_ids
        or source_rejected
        or central_rejected
        or source_dupes
        or central_dupes
        or mismatches
    ):
        return 2

    return 1 if missing or unexpected else 0


if __name__ == "__main__":
    sys.exit(main())
