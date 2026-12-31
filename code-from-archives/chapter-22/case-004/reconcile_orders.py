import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def load_gateway(path):
    records = []

    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            if not line.strip():
                continue

            fields = line.split()

            if len(fields) != 5:
                raise ValueError(
                    f"{path}:{number}: invalid record"
                )

            timestamp, request_id, pod, status, duration = fields

            records.append({
                "timestamp": timestamp,
                "request_id": request_id,
                "pod": pod,
                "status": int(status),
                "duration_seconds": float(duration),
            })

    return records


def load_orders(path):
    by_request = defaultdict(list)
    by_operation = defaultdict(list)

    with path.open(
        encoding="utf-8", newline=""
    ) as source:
        for row in csv.DictReader(source):
            by_request[row["request_id"]].append(row)
            by_operation[row["operation_id"]].append(row)

    return by_request, by_operation


def reconcile(gateway, orders):
    for record in gateway:
        matches = orders.get(record["request_id"], [])

        yield {
            **record,
            "order_ids": [
                row["order_id"] for row in matches
            ],
            "order_record_found": bool(matches),
            "http_error_with_order_record": (
                record["status"] >= 400 and bool(matches)
            ),
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gateway", type=Path)
    parser.add_argument("orders", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    gateway = load_gateway(args.gateway)
    orders, operations = load_orders(args.orders)

    results = list(reconcile(gateway, orders))

    duplicate_operations = {
        operation: sorted({
            row["order_id"] for row in rows
        })
        for operation, rows in operations.items()
        if len({
            row["order_id"] for row in rows
        }) > 1
    }

    summary = {
        "gateway_records": len(results),
        "requests_with_order_records": sum(
            row["order_record_found"] for row in results
        ),
        "http_errors_with_order_records": sum(
            row["http_error_with_order_record"]
            for row in results
        ),
        "duplicate_operations": duplicate_operations,
    }

    with args.output.open(
        "x", encoding="utf-8"
    ) as destination:
        for row in results:
            destination.write(json.dumps(row) + "\n")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
