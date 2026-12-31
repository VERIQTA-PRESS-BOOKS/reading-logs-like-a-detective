
import argparse
import calendar
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def timestamp_ns(value):
    timestamp = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp has no timezone")

    utc = timestamp.astimezone(timezone.utc)

    seconds = calendar.timegm(utc.utctimetuple())

    return seconds * 1_000_000_000 + utc.microsecond * 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()

    values = []
    skipped = 0

    try:
        with args.file.open(encoding="utf-8") as source:
            for line in source:
                try:
                    record = json.loads(line)

                    if record.get("service") != "orders-api":
                        skipped += 1
                        continue

                    request_id = record.get("request_id", "")

                    if not request_id.startswith(
                        f"logging-{args.run_id}-"
                    ):
                        skipped += 1
                        continue

                    timestamp = timestamp_ns(
                        record["timestamp"]
                    )

                    values.append(
                        (timestamp, line.rstrip("\r\n"))
                    )

                except (
                    ValueError,
                    KeyError,
                    TypeError,
                    AttributeError,
                ):
                    skipped += 1

    except (OSError, UnicodeError) as exc:
        print(f"Read failed: {exc}", file=sys.stderr)
        return 2

    if not values:
        print("No matching records", file=sys.stderr)
        return 2

    if len(values) > 10000:
        print("Laboratory batch limit exceeded", file=sys.stderr)
        return 2

    values.sort(key=lambda item: item[0])

    payload = {
        "streams": [
            {
                "stream": {
                    "environment": "lab",
                    "service": "orders-api",
                    "source": "chapter-18"
                },
                "values": [
                    [str(timestamp), line]
                    for timestamp, line in values
                ]
            }
        ]
    }

    request = urllib.request.Request(
        "http://127.0.0.1:13100/loki/api/v1/push",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            request,
            timeout=10,
        ) as response:
            status = response.status

    except urllib.error.HTTPError as exc:
        print(f"Delivery rejected: HTTP {exc.code}", file=sys.stderr)
        print(
            exc.read(4096).decode(errors="replace"),
            file=sys.stderr,
        )
        return 3

    except (OSError, urllib.error.URLError) as exc:
        print(f"Delivery failed: {exc}", file=sys.stderr)
        return 3

    print(f"Selected records: {len(values)}")
    print(f"Skipped records: {skipped}")
    print(f"Delivery HTTP status: {status}")

    return 0 if status == 204 else 3


if __name__ == "__main__":
    sys.exit(main())
