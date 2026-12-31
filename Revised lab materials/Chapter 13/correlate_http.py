#!/usr/bin/env python3

import argparse
import csv
import json
import re

from collections import defaultdict
from pathlib import Path


def read_jsonl(path):
    records = []

    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, 1):

            try:
                record = json.loads(line)

            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path}:{number}: {exc}"
                ) from exc

            if not isinstance(record, dict):
                raise ValueError(
                    f"{path}:{number}: expected object"
                )

            records.append(record)

    return records


def group_by(records, field):
    grouped = defaultdict(list)

    for record in records:
        key = record.get(field)

        if not isinstance(key, str) or not key:
            raise ValueError(
                f"Missing or invalid field: {field}"
            )

        grouped[key].append(record)

    return grouped


def read_gateway_errors(path):
    grouped = defaultdict(list)

    pattern = re.compile(r"\*(\d+)\s")

    with path.open(encoding="utf-8") as file:
        for line in file:
            match = pattern.search(line)

            if match:
                grouped[match.group(1)].append(
                    line.rstrip("\n")
                )

    return grouped


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--directory",
        type=Path,
        default=Path("working"),
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    root = args.directory
    required = ("gateway-access.jsonl", "application.jsonl", "client.jsonl",
                "gateway-error.log", "orders.csv")
    missing = [name for name in required if not (root / name).is_file()]
    if missing:
        parser.error("Missing inputs: " + ", ".join(missing))
    if not args.output.parent.is_dir():
        parser.error(f"Create the report directory first: {args.output.parent}")

    gateway = read_jsonl(
        root / "gateway-access.jsonl"
    )

    applications = group_by(
        read_jsonl(root / "application.jsonl"),
        "request_id",
    )

    clients = group_by(
        read_jsonl(root / "client.jsonl"),
        "request_id",
    )

    gateway_errors = read_gateway_errors(
        root / "gateway-error.log"
    )

    with (root / "orders.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        orders = list(csv.DictReader(file))

    orders_by_request = group_by(
        orders, "request_id"
    )

    orders_by_operation = group_by(
        orders, "operation_id"
    )

    with args.output.open(
        "x", encoding="utf-8"
    ) as output:

        for record in gateway:

            request_id = record["request_id"]

            app_records = applications.get(
                request_id, []
            )

            matching_orders = orders_by_request.get(
                request_id, []
            )

            completed = [
                event for event in app_records
                if event.get("event")
                == "request_completed"
            ]

            report = {
                "request_id": request_id,
                "gateway_status": record["status"],
                "gateway_completed_at": record["timestamp"],
                "upstream_status": record["upstream_status"],
                "upstream_addr": record["upstream_addr"],
                "request_time": record["request_time"],
                "upstream_header_time":
                    record["upstream_header_time"],
                "application_statuses": [
                    event.get("status")
                    for event in completed
                ],
                "application_events": app_records,
                "gateway_error_candidates":
                    gateway_errors.get(
                        record["connection"], []
                    ),
                "client_events": clients.get(
                    request_id, []
                ),
                "committed_orders": matching_orders,
                "related_operation_orders": [
                    {
                        "operation_id": order["operation_id"],
                        "orders": orders_by_operation[
                            order["operation_id"]
                        ],
                    }
                    for order in matching_orders
                ],
            }

            output.write(
                json.dumps(
                    report,
                    separators=(",", ":"),
                ) + "\n"
            )

    print(
        f"Correlated {len(gateway)} gateway records."
    )

    print(f"Report: {args.output}")


if __name__ == "__main__":
    try:
        main()
    except FileExistsError as exc:
        raise SystemExit(f"Report already exists: {exc.filename}. Choose a new output path.") from None
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"Could not correlate the supplied evidence: {exc}") from None