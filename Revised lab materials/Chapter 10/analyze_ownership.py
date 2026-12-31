
#!/usr/bin/env python3

from validate_evidence import load_jsonl

from datetime import datetime
from pathlib import Path


SOURCE = Path("working/application.jsonl")


def parse_time(value):

    result = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if result.utcoffset() is None:
        raise ValueError(
            "Timestamp must contain a timezone"
        )

    return result


def load_records(path):

    records = load_jsonl(path)

    return sorted(
        records,
        key=lambda record: parse_time(
            record["timestamp"]
        )
    )


def main():

    records = load_records(SOURCE)

    active = {}
    completed = []
    anomalies = []

    peak = 0
    acquisition_failures = 0

    for record in records:

        event = record["event"]
        timestamp = parse_time(record["timestamp"])

        if event == "database_connection_acquired":

            connection = record["connection_id"]
            request = record["request_id"]

            if connection in active:

                anomalies.append(
                    f"Repeated acquisition: {connection}"
                )

                continue

            active[connection] = {
                "request_id": request,
                "started": timestamp
            }

            peak = max(peak, len(active))

        elif event == "database_connection_released":

            connection = record["connection_id"]
            request = record["request_id"]

            owner = active.get(connection)

            if owner is None:

                anomalies.append(
                    f"Unmatched release: {connection}"
                )

                continue

            if owner["request_id"] != request:

                anomalies.append(
                    f"Ownership mismatch: {connection}"
                )

                continue

            elapsed_ms = (
                timestamp - owner["started"]
            ).total_seconds() * 1000

            completed.append({
                "connection_id": connection,
                "request_id": request,
                "held_ms": round(elapsed_ms, 3)
            })

            del active[connection]

        elif event == "database_pool_acquire_failed":

            acquisition_failures += 1

    print(
        f"{'CONNECTION':<12}"
        f"{'REQUEST':<14}"
        f"{'HELD_MS':>10}"
    )

    for item in completed:

        print(
            f"{item['connection_id']:<12}"
            f"{item['request_id']:<14}"
            f"{item['held_ms']:>10.3f}"
        )

    print()
    print(f"Completed ownership intervals: {len(completed)}")
    print(f"Peak observed ownership: {peak}")
    print(f"Acquisition failures: {acquisition_failures}")
    print(f"Unclosed ownership intervals: {len(active)}")
    print(f"Ownership anomalies: {len(anomalies)}")

    for connection, owner in active.items():

        print(
            "Unclosed interval:",
            connection,
            owner["request_id"]
        )

    for anomaly in anomalies:
        print("Evidence anomaly:", anomaly)


if __name__ == "__main__":

    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Ownership analysis failed: {error}") from None
