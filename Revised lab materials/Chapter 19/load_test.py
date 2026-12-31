
import argparse
import concurrent.futures
import json
import math
import time
import urllib.error
import urllib.request

from collections import Counter


TARGETS = {
    "defective": "http://127.0.0.1:19081/orders",
    "corrected": "http://127.0.0.1:19082/orders",
}


def send_request(url):
    started = time.monotonic()

    request = urllib.request.Request(
        url,
        data=b"{}",
        headers={
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            request, timeout=5
        ) as response:
            response.read(4096)
            status = str(response.status)

    except urllib.error.HTTPError as exc:
        status = str(exc.code)
        exc.close()

    except (OSError, urllib.error.URLError):
        status = "transport_error"

    duration = time.monotonic() - started

    return status, duration


def percentile(values, quantile):
    ordered = sorted(values)

    index = max(
        0,
        math.ceil(quantile * len(ordered)) - 1,
    )

    return ordered[index]


parser = argparse.ArgumentParser()

parser.add_argument(
    "mode",
    choices=TARGETS,
)

parser.add_argument(
    "--requests",
    type=int,
    default=240,
)

parser.add_argument(
    "--concurrency",
    type=int,
    default=16,
)

args = parser.parse_args()

if not 1 <= args.requests <= 1000:
    parser.error("Requests must be between 1 and 1000")

if not 1 <= args.concurrency <= 32:
    parser.error("Concurrency must be between 1 and 32")

started = time.monotonic()

with concurrent.futures.ThreadPoolExecutor(
    max_workers=args.concurrency
) as executor:

    results = list(
        executor.map(
            send_request,
            [TARGETS[args.mode]] * args.requests,
        )
    )

elapsed = time.monotonic() - started

counts = Counter(
    status for status, _ in results
)

durations = [
    duration for _, duration in results
]

report = {
    "mode": args.mode,
    "requests": args.requests,
    "concurrency": args.concurrency,
    "outcomes": dict(counts),
    "elapsed_seconds": round(elapsed, 3),
    "completion_rate_per_second": round(
        len(results) / elapsed, 2
    ),
    "p50_ms": round(
        percentile(durations, 0.50) * 1000, 2
    ),
    "p95_ms": round(
        percentile(durations, 0.95) * 1000, 2
    ),
    "p99_ms": round(
        percentile(durations, 0.99) * 1000, 2
    ),
}

print(json.dumps(report, indent=2))
if counts["transport_error"]:
    raise SystemExit(2)
