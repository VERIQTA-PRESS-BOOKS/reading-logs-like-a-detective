
import argparse
import csv
import sys
from datetime import datetime


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    args = parser.parse_args()

    previous = None
    peak_queue = 0
    anomalies = 0
    rows = 0

    try:
        with open(args.file, newline="", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                timestamp = datetime.fromisoformat(
                    row["timestamp"].replace("Z", "+00:00")
                )

                if timestamp.tzinfo is None:
                    raise ValueError("Missing timezone")

                received = int(row["received_total"])
                delivered = int(row["delivered_total"])
                dropped = int(row["dropped_total"])
                queued = int(row["queued_records"])

                if min(received, delivered, dropped, queued) < 0:
                    raise ValueError("Negative counter")

                rows += 1
                peak_queue = max(peak_queue, queued)

                balance = received - delivered - dropped - queued

                if balance != 0:
                    anomalies += 1
                    print(
                        f"{timestamp.isoformat()} "
                        f"accounting_difference={balance}"
                    )

                if previous is not None:
                    old_time, old_received, old_delivered, old_dropped = previous

                    seconds = (timestamp - old_time).total_seconds()

                    if seconds <= 0:
                        raise ValueError("Non-increasing timestamp")

                    changes = (
                        received - old_received,
                        delivered - old_delivered,
                        dropped - old_dropped,
                    )

                    if min(changes) < 0:
                        raise ValueError(
                            "Counter reset or inconsistent counter"
                        )

                    print(
                        f"{timestamp.isoformat()} "
                        f"received_delta={changes[0]} "
                        f"delivered_delta={changes[1]} "
                        f"dropped_delta={changes[2]} "
                        f"queued={queued}"
                    )

                previous = (
                    timestamp,
                    received,
                    delivered,
                    dropped,
                )

    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print(f"Analysis failed: {exc}", file=sys.stderr)
        return 2

    if not rows:
        print("No counter observations", file=sys.stderr)
        return 2

    print("\nSummary")
    print(f"Observations: {rows}")
    print(f"Peak observed queue: {peak_queue}")
    print(f"Final cumulative discarded records: {previous[3]}")
    print(f"Accounting anomalies: {anomalies}")

    return 1 if anomalies else 0


if __name__ == "__main__":
    sys.exit(main())
