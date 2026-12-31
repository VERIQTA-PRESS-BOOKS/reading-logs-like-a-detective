#!/usr/bin/env python3

import argparse
import json
import sys

from pathlib import Path


REQUIRED_FIELDS = (
    "timestamp",
    "service",
    "level",
    "request_id",
    "event",
)


def validate_record(record):

    if not isinstance(record, dict):
        raise ValueError(
            "Expected a JSON object"
        )

    for field in REQUIRED_FIELDS:

        if field not in record:
            raise ValueError(
                f"Missing field: {field}"
            )

        if not isinstance(record[field], str):
            raise ValueError(
                f"Expected string field: {field}"
            )


def reject_constant(value):
    raise ValueError(
        f"Invalid JSON constant: {value}"
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "source",
        type=Path,
    )

    parser.add_argument(
        "--rejected",
        type=Path,
        default=Path("rejected-records.jsonl"),
    )

    args = parser.parse_args()

    total = 0
    valid = 0
    rejected = 0

    try:

        with (
            args.source.open("rb") as source,
            args.rejected.open(
                "x",
                encoding="utf-8",
            ) as rejected_file,
        ):

            for number, raw in enumerate(
                source,
                start=1,
            ):

                total += 1

                try:

                    text = raw.decode("utf-8")

                    record = json.loads(
                        text,
                        parse_constant=reject_constant,
                    )

                    validate_record(record)

                    valid += 1

                except (
                    UnicodeDecodeError,
                    ValueError,
                ) as error:

                    rejected += 1

                    rejected_file.write(
                        json.dumps({
                            "line": number,
                            "reason": str(error),
                            "raw_hex": raw.hex(),
                        }) + "\n"
                    )

    except OSError as error:

        print(
            f"Evidence retrieval failed: {error}",
            file=sys.stderr,
        )

        return 2

    print(f"Physical lines: {total}")
    print(f"Accepted records: {valid}")
    print(f"Rejected lines: {rejected}")
    print(f"Rejected output: {args.rejected}")

    return 1 if rejected else 0


if __name__ == "__main__":
    raise SystemExit(main())
