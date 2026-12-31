#!/usr/bin/env python3

import argparse
import json
import sys

from collections import Counter
from pathlib import Path

from validate_jsonl import (
    validate_record,
    reject_constant,
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "source",
        type=Path,
    )

    parser.add_argument(
        "--request",
        default="req-8607",
    )

    args = parser.parse_args()

    event_counts = Counter()
    severity_counts = Counter()

    request_ids = set()

    accepted = 0
    rejected = 0
    selected = 0

    try:

        with args.source.open("rb") as source:

            for number, raw in enumerate(
                source,
                start=1,
            ):

                try:

                    record = json.loads(
                        raw.decode("utf-8"),
                        parse_constant=reject_constant,
                    )

                    validate_record(record)

                except (
                    UnicodeDecodeError,
                    ValueError,
                ) as error:

                    rejected += 1

                    print(
                        f"Rejected line {number}: {error}",
                        file=sys.stderr,
                    )

                    continue

                accepted += 1

                service = record["service"]
                event = record["event"]
                level = record["level"]
                request_id = record["request_id"]

                event_counts[(service, event)] += 1
                severity_counts[level] += 1

                request_ids.add(request_id)

                if request_id == args.request:
                    selected += 1

    except OSError as error:

        print(
            f"Unable to read evidence: {error}",
            file=sys.stderr,
        )

        return 2

    print(f"Accepted records: {accepted}")
    print(f"Rejected lines: {rejected}")
    print(f"Distinct request IDs: {len(request_ids)}")
    print(f"Selected request: {args.request}")
    print(f"Selected records: {selected}")

    print("\nSeverity distribution:")

    for level, count in sorted(
        severity_counts.items()
    ):
        print(f"{level:10} {count}")

    print("\nEvent frequencies:")

    ordered = sorted(
        event_counts.items(),
        key=lambda item: (-item[1], item[0]),
    )

    for (service, event), count in ordered:

        print(
            f"{service:22} "
            f"{event:30} "
            f"{count}"
        )

    return 1 if rejected else 0


if __name__ == "__main__":
    raise SystemExit(main())
