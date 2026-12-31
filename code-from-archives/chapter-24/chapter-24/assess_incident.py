
#!/usr/bin/env python3

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_jsonl(path):
    records = []

    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path}:{number}: invalid JSON"
                ) from exc

            if not isinstance(record, dict):
                raise ValueError(
                    f"{path}:{number}: expected JSON object"
                )

            records.append(record)

    return records


def parse_timestamp(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def connection_ownership(records, request_id):
    selected = [
        record for record in records
        if record.get("request_id") == request_id
    ]

    acquired = [
        record for record in selected
        if record["event"] == "connection_acquired"
    ]

    released = [
        record for record in selected
        if record["event"] == "connection_released"
    ]

    if len(acquired) != 1 or len(released) != 1:
        raise ValueError(
            "Expected exactly one acquisition and release"
        )

    if acquired[0]["connection_id"] != released[0]["connection_id"]:
        raise ValueError("Connection identifiers do not match")

    start = parse_timestamp(acquired[0]["timestamp"])
    end = parse_timestamp(released[0]["timestamp"])

    duration = (end - start).total_seconds()

    if duration < 0:
        raise ValueError("Negative connection ownership duration")

    return duration


def assess_recovery(rows):
    results = []

    for row in rows:
        total = int(row["eligible_requests"])
        bad = int(row["bad_requests"])
        latency = float(row["p95_ms"])
        ready = int(row["ready_replicas"])
        expected = int(row["expected_replicas"])
        backlog = int(row["notification_backlog"])

        if total <= 0 or not 0 <= bad <= total:
            raise ValueError("Invalid request counts")

        if latency < 0 or backlog < 0:
            raise ValueError("Invalid recovery measurements")

        if expected <= 0 or not 0 <= ready <= expected:
            raise ValueError("Invalid replica counts")

        good_rate = ((total - bad) / total) * 100

        checkout_targets_met = (
            good_rate >= 99.9
            and latency <= 300
            and ready == expected
        )

        results.append({
            "window_end": row["window_end"],
            "good_rate": good_rate,
            "p95_ms": latency,
            "checkout_targets_met": checkout_targets_met,
            "queue_target_met": backlog <= 50,
            "notification_backlog": backlog
        })

    return results


def reconciliation_candidates(rows):
    grouped = defaultdict(list)

    for row in rows:
        grouped[row["operation_id"]].append(row)

    candidates = []

    for operation_id, operations in sorted(grouped.items()):
        reasons = []

        order_ids = {
            row["order_id"]
            for row in operations
            if row["order_id"]
        }

        if len(order_ids) > 1:
            reasons.append("multiple_order_records")

        if any(
            row["payment_status"] in {"unknown", "pending"}
            for row in operations
        ):
            reasons.append("uncertain_payment_outcome")

        if any(
            int(row["http_status"]) >= 500
            and row["payment_status"] == "captured"
            for row in operations
        ):
            reasons.append("captured_payment_with_http_failure")

        if any(
            row["notification_status"] in {
                "unknown", "not_attempted"
            }
            for row in operations
        ):
            reasons.append("notification_outcome_requires_review")

        if reasons:
            candidates.append({
                "operation_id": operation_id,
                "reasons": reasons
            })

    return candidates


def review_actions(actions):
    results = []

    for action in actions:
        recorded_approval = (
            action.get("approval_status") == "approved"
            and bool(action.get("approval_ref"))
        )

        results.append({
            "action_id": action["action_id"],
            "recorded_approval": recorded_approval,
            "verification_defined": action.get(
                "verification_defined", False
            ),
            "execution_authorized_by_tool": False
        })

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Assess synthetic VQ-INC-024 evidence"
    )

    parser.add_argument(
        "--evidence",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True
    )

    args = parser.parse_args()

    application = read_jsonl(
        args.evidence / "application.jsonl"
    )

    recovery = assess_recovery(
        read_csv(args.evidence / "recovery-metrics.csv")
    )

    reconciliation = reconciliation_candidates(
        read_csv(args.evidence / "business-state.csv")
    )

    with (
        args.evidence / "action-proposals.json"
    ).open(encoding="utf-8") as handle:
        actions = json.load(handle)

    report = {
        "incident_id": "VQ-INC-024",
        "evidence_type": "synthetic_training_data",
        "request_id": "req-2401",
        "connection_ownership_seconds": connection_ownership(
            application, "req-2401"
        ),
        "recovery_observations": recovery,
        "reconciliation_candidates": reconciliation,
        "action_review": review_actions(actions),
        "limitations": [
            "Selected evidence only",
            "No authoritative payment transaction records",
            "Recorded approval is not independently authenticated",
            "No production actions are executed",
            "Incident closure requires human review"
        ]
    }

    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")

    print("Incident:", report["incident_id"])
    print(
        "Connection ownership:",
        f'{report["connection_ownership_seconds"]:.3f}s'
    )
    print("Recovery windows:", len(recovery))
    print("Reconciliation candidates:", len(reconciliation))
    print("Latest checkout targets met:",
          recovery[-1]["checkout_targets_met"])
    print("Latest queue target met:",
          recovery[-1]["queue_target_met"])
    print("Production actions executed: 0")
    print("Report:", args.output)


if __name__ == "__main__":
    main()
