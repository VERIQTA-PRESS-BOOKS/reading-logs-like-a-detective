import argparse
import json
from collections import Counter
from pathlib import Path


def load_records(path):
    records = []

    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path}:{line_number}: invalid JSON: {exc}"
                ) from exc

            if not isinstance(record, dict):
                raise ValueError(
                    f"{path}:{line_number}: expected JSON object"
                )

            records.append(record)

    return records


def main():
    parser = argparse.ArgumentParser(
        description="Inspect structured log evidence"
    )
    parser.add_argument("file", type=Path)
    args = parser.parse_args()

    try:
        records = load_records(args.file)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")

    print(f"File: {args.file}")
    print(f"Records: {len(records)}")

    fields = Counter(
        field
        for record in records
        for field in record
    )

    print("\nField coverage:")

    for field, count in sorted(fields.items()):
        print(f"  {field}: {count}/{len(records)}")

    print("\nRequest identifiers:")

    identifiers = Counter(
        str(record["request_id"])
        if "request_id" in record
        else "[MISSING]"
        for record in records
    )

    for request_id, count in sorted(identifiers.items()):
        print(f"  {request_id}: {count}")

    print("\nRecorded severities:")

    severities = Counter(
        str(record.get("level",
            record.get("severity", "[MISSING]")))
        for record in records
    )

    for severity, count in sorted(severities.items()):
        print(f"  {severity}: {count}")


if __name__ == "__main__":
    main()
