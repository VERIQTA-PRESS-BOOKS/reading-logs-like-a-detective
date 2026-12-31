#!/usr/bin/env python3

import argparse
import csv
import json
import sys

from pathlib import Path


IDENTITY_FIELDS = (
    "request_id",
    "correlation_id",
    "order_id",
    "event_id",
    "transaction_id",
    "trace_id",
)


SNAPSHOT_FIELDS = "order_id,request_id,correlation_id,product_id,quantity,created_at".split(",")


def extract_identities(record, fields):

    identities = set()

    for field in fields:

        value = record.get(field)

        if isinstance(value, str) and value:

            identities.add((field, value))

    return identities


def load_records(paths):

    records = []

    for path in paths:

        with path.open(encoding="utf-8") as source:

            if path.suffix == ".csv":

                reader = csv.DictReader(source)
                if reader.fieldnames != SNAPSHOT_FIELDS:
                    raise ValueError(f"{path}: unexpected order snapshot header")

                for row in reader:
                    if None in row or any(value is None for value in row.values()):
                        raise ValueError(f"{path}:{reader.line_num}: malformed snapshot row")

                    records.append({
                        "source_file": str(path),
                        "source_line": reader.line_num,
                        "record": row,
                    })

            elif path.suffix == ".jsonl":

                for line_number, line in enumerate(
                    source, start=1
                ):

                    record = json.loads(line)

                    if not isinstance(record, dict):

                        raise ValueError(
                            f"{path}:{line_number}: "
                            "Expected JSON object"
                        )

                    records.append({
                        "source_file": str(path),
                        "source_line": line_number,
                        "record": record,
                    })

            else:

                raise ValueError(
                    f"Unsupported file type: {path}"
                )

    return records


def correlate(records, request_id, include_workflow):

    fields = set(IDENTITY_FIELDS)

    if not include_workflow:

        fields.remove("correlation_id")

    known = {
        ("request_id", request_id)
    }

    indexed = [
        (
            item,
            extract_identities(
                item["record"], fields
            ),
        )
        for item in records
    ]

    selected = {}

    changed = True

    while changed:

        changed = False

        for index, (item, identities) in enumerate(
            indexed
        ):

            if index in selected:
                continue

            matched = identities & known

            if not matched:
                continue

            selected[index] = {
                **item,
                "matched_on": [
                    {
                        "field": field,
                        "value": value,
                    }
                    for field, value in sorted(matched)
                ],
            }

            known.update(identities)

            changed = True

    return known, list(selected.values())


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Reconstruct related evidence using "
            "defined correlation identities."
        )
    )

    parser.add_argument(
        "--request",
        required=True,
    )

    parser.add_argument(
        "--include-workflow",
        action="store_true",
    )

    parser.add_argument(
        "--output",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "sources",
        nargs="+",
        type=Path,
    )

    args = parser.parse_args()

    resolved_sources = [
        path.resolve()
        for path in args.sources
    ]

    if len(resolved_sources) != len(
        set(resolved_sources)
    ):

        parser.error("Duplicate source paths")

    if args.output.resolve() in resolved_sources:

        parser.error(
            "Output must not replace source evidence"
        )

    try:

        records = load_records(args.sources)

        identities, selected = correlate(
            records,
            args.request,
            args.include_workflow,
        )

        with args.output.open(
            "x", encoding="utf-8"
        ) as output:

            for item in selected:

                output.write(
                    json.dumps(item) + "\n"
                )

    except (
        OSError,
        ValueError,
        csv.Error,
        UnicodeError,
    ) as error:

        print(
            f"Investigation failed: {error}",
            file=sys.stderr,
        )

        return 2

    print(f"Input records: {len(records)}")
    print(f"Matched records: {len(selected)}")
    print("Discovered identities:")

    for field, value in sorted(identities):

        print(f"  {field}: {value}")

    print(f"Derived evidence: {args.output}")

    return 0 if selected else 1


if __name__ == "__main__":

    raise SystemExit(main())
