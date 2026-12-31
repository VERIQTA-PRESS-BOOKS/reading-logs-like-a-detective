#!/usr/bin/env python3

import json
import math
import statistics

from collections import defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path("working")


def load_jsonl(filename):

    path = ROOT / filename

    with path.open(encoding="utf-8") as source:

        for line_number, line in enumerate(
            source, start=1
        ):

            try:

                record = json.loads(line)

                if not isinstance(record, dict):
                    raise ValueError(
                        "Expected JSON object"
                    )

                yield record

            except ValueError as error:

                raise ValueError(
                    f"{path}:{line_number}: {error}"
                ) from error


def parse_time(value):

    timestamp = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if timestamp.utcoffset() is None:

        raise ValueError(
            "Timestamp must include timezone"
        )

    return timestamp


def nearest_rank(values, percentile):

    if not values:
        return None

    if not 0 < percentile <= 100:

        raise ValueError(
            "Percentile must be in (0, 100]"
        )

    ordered = sorted(values)

    rank = math.ceil(
        percentile * len(ordered) / 100
    )

    return ordered[rank - 1]


def summarize(records):

    total = len(records)

    failures = sum(
        500 <= record["status"] < 600
        for record in records
    )

    durations = [
        record["duration_ms"]
        for record in records
    ]

    return {
        "requests": total,
        "failures": failures,
        "failure_rate": (
            100 * failures / total
            if total else None
        ),
        "mean_ms": (
            statistics.mean(durations)
            if durations else None
        ),
        "p50_ms": nearest_rank(durations, 50),
        "p95_ms": nearest_rank(durations, 95),
        "p99_ms": nearest_rank(durations, 99),
        "max_ms": (
            max(durations)
            if durations else None
        )
    }


def minute_key(record):

    return record["timestamp"][:16]


def main():

    records = list(
        load_jsonl("gateway.jsonl")
    )

    seen = set()

    by_hour = defaultdict(list)
    by_minute = defaultdict(list)
    by_instance = defaultdict(list)

    for record in records:

        request_id = record["request_id"]

        if request_id in seen:

            raise ValueError(
                f"Duplicate request ID: {request_id}"
            )

        seen.add(request_id)

        timestamp = parse_time(
            record["timestamp"]
        )

        if timestamp.utcoffset().total_seconds() != 0:

            raise ValueError(
                "Fixture requires UTC timestamps"
            )

        status = record["status"]
        duration = record["duration_ms"]

        if type(status) is not int:

            raise ValueError(
                "Expected integer HTTP status"
            )

        if not 100 <= status <= 599:

            raise ValueError(
                "Invalid HTTP status"
            )

        if (
            type(duration) not in (int, float)
            or not math.isfinite(duration)
            or duration < 0
        ):

            raise ValueError(
                "Invalid request duration"
            )

        hour = record["timestamp"][:13]

        by_hour[hour].append(record)

        by_minute[
            minute_key(record)
        ].append(record)

        by_instance[
            (hour, record["upstream_instance"])
        ].append(record)

    minute_summaries = {
        minute: summarize(group)
        for minute, group in sorted(
            by_minute.items()
        )
    }

    failed_minutes = [
        minute
        for minute, result in minute_summaries.items()
        if result["failures"] > 0
    ]

    failed_times = [
        parse_time(minute + ":00Z")
        for minute in failed_minutes
    ]

    intervals = [
        (current - previous).total_seconds()
        for previous, current in zip(
            failed_times,
            failed_times[1:]
        )
    ]

    exhausted_minutes = {
        minute_key(record)
        for record in load_jsonl("pool.jsonl")
        if record["instance"] == "orders-api-b"
        and record["available"] == 0
    }

    refresh_minutes = {
        minute_key(record)
        for record in load_jsonl("scheduler.jsonl")
        if record["event"] == "refresh_started"
        and record["instance"] == "orders-api-b"
        and record["service"] == "cache-refresh"
    }

    failure_set = set(failed_minutes)

    report = {
        "overall": summarize(records),

        "hourly": {
            hour: summarize(group)
            for hour, group in sorted(
                by_hour.items()
            )
        },

        "instances": [
            {
                "hour": hour,
                "instance": instance,
                **summarize(group)
            }
            for (hour, instance), group in sorted(
                by_instance.items()
            )
        ],

        "failed_minutes": failed_minutes,

        "recurrence_intervals_seconds": intervals,

        "median_recurrence_seconds": (
            statistics.median(intervals)
            if intervals else None
        ),

        "failure_windows_with_pool_exhaustion": len(
            failure_set & exhausted_minutes
        ),

        "failure_windows_with_refresh_activity": len(
            failure_set & refresh_minutes
        ),

        "refresh_windows_without_failures": sorted(
            refresh_minutes - failure_set
        ),

        "failure_windows_without_refresh": sorted(
            failure_set - refresh_minutes
        ),

        "minute_summaries": minute_summaries
    }

    with Path("pattern-report.json").open(
        "x", encoding="utf-8"
    ) as output:

        json.dump(
            report,
            output,
            indent=2
        )

        output.write("\n")

    overall = report["overall"]

    print(f"Requests: {overall['requests']}")
    print(f"Failures: {overall['failures']}")

    print(
        "Overall failure rate: "
        f"{overall['failure_rate']:.2f}%"
    )

    print(
        "Recurring failure windows: "
        f"{len(failed_minutes)}"
    )

    print(
        "Median recurrence: "
        f"{report['median_recurrence_seconds']} seconds"
    )

    print(
        "Failure windows with pool exhaustion: "
        f"{report['failure_windows_with_pool_exhaustion']}"
    )

    print(
        "Failure windows with refresh activity: "
        f"{report['failure_windows_with_refresh_activity']}"
    )

    print("Report: pattern-report.json")


if __name__ == "__main__":

    try:
        main()
    except FileExistsError as error:
        raise SystemExit(
            f"Report already exists: {error.filename}. "
            "Save the existing report under a different name before analyzing again."
        ) from None
