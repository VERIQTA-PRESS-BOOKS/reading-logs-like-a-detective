import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def read_csv(path, required_fields):
    with path.open(
        encoding="utf-8", newline=""
    ) as source:
        reader = csv.DictReader(source)

        if not reader.fieldnames:
            raise ValueError(f"{path}: missing header")

        missing = set(required_fields) - set(
            reader.fieldnames
        )

        if missing:
            raise ValueError(
                f"{path}: missing fields {sorted(missing)}"
            )

        records = []

        for number, row in enumerate(reader, 2):
            if None in row or any(
                row.get(field) in (None, "")
                for field in required_fields
            ):
                raise ValueError(
                    f"{path}:{number}: invalid record"
                )

            records.append(row)

        return records


def unique_index(records, field):
    index = {}

    for record in records:
        key = record[field]

        if key in index:
            raise ValueError(
                f"Duplicate {field}: {key}"
            )

        index[key] = record

    return index


def group_records(records, field):
    groups = defaultdict(list)

    for record in records:
        groups[record[field]].append(record)

    return groups


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "evidence_directory", type=Path
    )

    parser.add_argument(
        "output", type=Path
    )

    args = parser.parse_args()
    directory = args.evidence_directory

    gateway = read_csv(
        directory / "gateway.csv",
        ["request_id", "operation_id", "status"]
    )

    orders = read_csv(
        directory / "orders.csv",
        [
            "order_id",
            "request_id",
            "operation_id",
            "amount_minor",
            "currency",
        ]
    )

    payments = read_csv(
        directory / "payments.csv",
        [
            "payment_id",
            "order_id",
            "operation_id",
            "amount_minor",
            "currency",
            "status",
        ]
    )

    events = read_csv(
        directory / "events.csv",
        ["event_id", "order_id", "publish_status"]
    )

    notifications = read_csv(
        directory / "notifications.csv",
        [
            "notification_id",
            "event_id",
            "order_id",
            "status",
        ]
    )

    requests = unique_index(gateway, "request_id")
    order_index = unique_index(orders, "order_id")
    event_index = unique_index(events, "event_id")

    unique_index(payments, "payment_id")
    unique_index(notifications, "notification_id")

    for request in gateway:
        status = int(request["status"])

        if not 100 <= status <= 599:
            raise ValueError("Invalid HTTP status")

    for order in orders:
        request = requests.get(order["request_id"])

        if not request:
            raise ValueError(
                "Order references unknown request"
            )

        if request["operation_id"] != order["operation_id"]:
            raise ValueError(
                "Order operation identifier mismatch"
            )

        if int(order["amount_minor"]) < 0:
            raise ValueError("Invalid order amount")

    for payment in payments:
        order = order_index.get(payment["order_id"])

        if not order:
            raise ValueError(
                "Payment references unknown order"
            )

        if (
            payment["operation_id"] != order["operation_id"]
            or payment["currency"] != order["currency"]
        ):
            raise ValueError(
                "Payment identity or currency mismatch"
            )

        if int(payment["amount_minor"]) < 0:
            raise ValueError("Invalid payment amount")

        if payment["status"] not in {
            "captured", "pending", "failed", "refunded"
        }:
            raise ValueError("Unknown payment status")

    for event in events:
        if event["order_id"] not in order_index:
            raise ValueError(
                "Event references unknown order"
            )

        if event["publish_status"] not in {
            "accepted", "unknown", "not_attempted"
        }:
            raise ValueError("Unknown publication status")

    for notification in notifications:
        event = event_index.get(notification["event_id"])

        if (
            not event
            or event["order_id"] != notification["order_id"]
        ):
            raise ValueError(
                "Notification reference mismatch"
            )

    orders_by_request = group_records(
        orders, "request_id"
    )

    orders_by_operation = group_records(
        orders, "operation_id"
    )

    payments_by_order = group_records(
        payments, "order_id"
    )

    events_by_order = group_records(
        events, "order_id"
    )

    notifications_by_order = group_records(
        notifications, "order_id"
    )

    results = []

    for request in gateway:
        request_id = request["request_id"]
        status = int(request["status"])

        matches = orders_by_request.get(
            request_id, []
        )

        flags = []
        details = []

        if status >= 400 and matches:
            flags.append(
                "http_error_with_durable_order"
            )

        if not matches:
            flags.append("order_record_not_found")

        for order in matches:
            order_id = order["order_id"]

            order_payments = payments_by_order.get(
                order_id, []
            )

            order_events = events_by_order.get(
                order_id, []
            )

            order_notifications = (
                notifications_by_order.get(
                    order_id, []
                )
            )

            if not order_payments:
                flags.append(
                    "payment_record_not_found"
                )

            if any(
                p["status"] == "pending"
                for p in order_payments
            ):
                flags.append("payment_pending")

            if not order_events:
                flags.append("event_record_not_found")

            for event in order_events:
                if event["publish_status"] != "accepted":
                    flags.append(
                        "publication_"
                        + event["publish_status"]
                    )

            if not any(
                n["status"] == "provider_accepted"
                for n in order_notifications
            ):
                flags.append(
                    "notification_acceptance_not_established"
                )

            details.append({
                "order_id": order_id,
                "payments": order_payments,
                "events": order_events,
                "notifications": order_notifications,
            })

        operation_id = request["operation_id"]

        if len(
            orders_by_operation.get(operation_id, [])
        ) > 1:
            flags.append("multiple_orders_for_operation")

        results.append({
            "request_id": request_id,
            "operation_id": operation_id,
            "http_status": status,
            "order_record_found": bool(matches),
            "details": details,
            "review_flags": sorted(set(flags)),
        })

    duplicate_operations = []

    for operation_id, matches in (
        orders_by_operation.items()
    ):
        if len(matches) <= 1:
            continue

        captured_by_currency = defaultdict(int)

        for order in matches:
            for payment in payments_by_order.get(
                order["order_id"], []
            ):
                if payment["status"] == "captured":
                    captured_by_currency[
                        payment["currency"]
                    ] += int(payment["amount_minor"])

        duplicate_operations.append({
            "operation_id": operation_id,
            "order_ids": sorted(
                order["order_id"]
                for order in matches
            ),
            "captured_minor_by_currency": dict(
                captured_by_currency
            ),
        })

    summary = {
        "selected_requests": len(results),
        "http_errors": sum(
            row["http_status"] >= 400
            for row in results
        ),
        "requests_with_order_records": sum(
            row["order_record_found"]
            for row in results
        ),
        "http_errors_with_order_records": sum(
            row["http_status"] >= 400
            and row["order_record_found"]
            for row in results
        ),
        "requests_requiring_review": sum(
            bool(row["review_flags"])
            for row in results
        ),
        "duplicate_operations": duplicate_operations,
    }

    report = {
        "summary": summary,
        "requests": results,
    }

    with args.output.open(
        "x", encoding="utf-8"
    ) as destination:
        json.dump(
            report,
            destination,
            indent=2
        )
        destination.write("\n")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
