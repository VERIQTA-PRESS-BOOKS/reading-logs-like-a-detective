
import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def parse_timestamp(value):
    timestamp = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp has no timezone")

    return timestamp


def main():
    parser = argparse.ArgumentParser(
        description="Analyze normalized network-flow evidence"
    )
    parser.add_argument("file", type=Path)
    args = parser.parse_args()

    groups = defaultdict(Counter)
    reasons = Counter()
    denied_destinations = Counter()

    first_denial = None
    last_denial = None

    accepted = 0
    rejected = 0

    try:
        with args.file.open(encoding="utf-8") as source:
            for line_number, line in enumerate(source, 1):
                try:
                    record = json.loads(line)

                    timestamp = parse_timestamp(
                        record["timestamp"]
                    )

                    source_ns = record["source_namespace"]
                    destination_ns = record["destination_namespace"]
                    destination_ip = record["destination_ip"]
                    port = record["destination_port"]
                    verdict = record["verdict"]

                    fields = (
                        source_ns,
                        destination_ns,
                        destination_ip,
                        verdict,
                    )

                    if not all(
                        isinstance(value, str)
                        for value in fields
                    ):
                        raise ValueError("Invalid string field")

                    if type(port) is not int or not 1 <= port <= 65535:
                        raise ValueError("Invalid destination port")

                    if verdict not in {"FORWARDED", "DROPPED"}:
                        raise ValueError("Unsupported verdict")

                    reason = record.get("reason", "UNSPECIFIED")

                    if not isinstance(reason, str):
                        raise ValueError("Invalid reason field")

                except (
                    json.JSONDecodeError,
                    KeyError,
                    ValueError,
                    TypeError,
                    AttributeError,
                ) as exc:
                    rejected += 1
                    print(
                        f"Rejected line {line_number}: {exc}",
                        file=sys.stderr,
                    )
                    continue

                accepted += 1

                key = (source_ns, destination_ns, port)
                groups[key][verdict] += 1

                if verdict == "DROPPED":
                    reasons[reason] += 1

                    denied_destinations[
                        (destination_ip, port)
                    ] += 1

                    if first_denial is None or timestamp < first_denial:
                        first_denial = timestamp

                    if last_denial is None or timestamp > last_denial:
                        last_denial = timestamp

    except (OSError, UnicodeError) as exc:
        print(f"Evidence error: {exc}", file=sys.stderr)
        return 2

    print("Network-flow evidence analysis")
    print("------------------------------")
    print(f"Accepted records: {accepted}")
    print(f"Rejected records: {rejected}")
    print()

    for key, counts in sorted(groups.items()):
        source_ns, destination_ns, port = key

        print(
            f"{source_ns} -> {destination_ns}:{port} "
            f"forwarded={counts['FORWARDED']} "
            f"dropped={counts['DROPPED']}"
        )

    print("\nObserved drop reasons:")

    for reason, count in reasons.most_common():
        print(f"  {reason}: {count}")

    print("\nDenied destinations:")

    for (address, port), count in sorted(
        denied_destinations.items()
    ):
        print(f"  {address}:{port}: {count}")

    if first_denial is not None:
        print(
            "\nFirst observed denial:",
            first_denial.isoformat(),
        )
        print(
            "Last observed denial:",
            last_denial.isoformat(),
        )

    return 2 if rejected or not accepted else 0


if __name__ == "__main__":
    sys.exit(main())
