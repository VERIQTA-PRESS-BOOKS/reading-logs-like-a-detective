import argparse
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from inspect_records import load_records


def parse_time(value):
    if not isinstance(value, str):
        raise ValueError("Expected timestamp string")

    timestamp = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp has no timezone")

    return timestamp


def record_key(record, collected=False):
    if collected:
        fields = (
            "service.name",
            "service.instance.id",
            "request_id",
            "severity",
            "message",
        )
    else:
        fields = (
            "service",
            "instance",
            "request_id",
            "level",
            "message",
        )

    values = tuple(record.get(field) for field in fields)

    if any(
        not isinstance(value, str) or not value
        for value in values
    ):
        raise ValueError(
            f"Incomplete correlation fields: {record}"
        )

    service, instance, request, level, message = values

    return (
        service,
        instance,
        request,
        level.upper(),
        message,
    )


def build_index(records, collected=False):
    index = defaultdict(list)

    for record in records:
        key = record_key(record, collected)
        index[key].append(record)

    return index


def compare(source_records, collected_records):
    source_index = build_index(source_records)
    collected_index = build_index(
        collected_records, collected=True
    )

    matched = 0
    unresolved = 0

    print("Request | Message | Time difference (ms)")

    for key in sorted(
        source_index.keys() | collected_index.keys()
    ):
        original = source_index.get(key, [])
        observed = collected_index.get(key, [])

        if len(original) != 1 or len(observed) != 1:
            unresolved += 1
            print(
                f"UNRESOLVED {key}: "
                f"source={len(original)}, "
                f"collected={len(observed)}"
            )
            continue

        event = original[0]
        collected = observed[0]

        event_time = parse_time(event["timestamp"])
        observed_time = parse_time(
            collected["observed_timestamp"]
        )

        difference = (
            observed_time - event_time
        ).total_seconds() * 1000

        print(
            f"{key[2]} | {key[4]} | "
            f"{difference:.0f}"
        )

        if (
            collected.get("@timestamp")
            != collected.get("observed_timestamp")
        ):
            print("  WARNING: timestamp mapping differs")

        matched += 1

    print(f"\nUnique candidate matches: {matched}")
    print(f"Unresolved keys: {unresolved}")
    print(
        "Time differences are not verified "
        "collection latencies."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Compare source and collected evidence"
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("collected", type=Path)
    args = parser.parse_args()

    try:
        compare(
            load_records(args.source),
            load_records(args.collected),
        )
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
