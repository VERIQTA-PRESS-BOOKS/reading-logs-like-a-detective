#!/usr/bin/env python3

import argparse
import json
import sys

from datetime import datetime, timedelta, timezone
from pathlib import Path


def parse_timestamp(value):

    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string")

    if value.endswith("Z"):
        value = value[:-1] + "+00:00"

    parsed = datetime.fromisoformat(value)

    if parsed.utcoffset() is None:
        raise ValueError("Missing timezone information")

    return parsed.astimezone(timezone.utc)


def format_timestamp(value):

    return value.isoformat(
        timespec="microseconds"
    ).replace("+00:00", "Z")


def require_integer(value, field):

    if type(value) is not int:
        raise ValueError(
            f"{field} must be an integer"
        )

    return value


def load_calibration(path):

    with path.open(encoding="utf-8") as source:
        calibration = json.load(source)

    if (
        calibration["offset_definition"]
        != "source_minus_reference"
    ):
        raise ValueError(
            "Unsupported clock offset convention"
        )

    valid_from = parse_timestamp(
        calibration["valid_from"]
    )

    valid_until = parse_timestamp(
        calibration["valid_until"]
    )

    if valid_from >= valid_until:
        raise ValueError(
            "Invalid calibration validity window"
        )

    for host, values in calibration["hosts"].items():

        require_integer(
            values["offset_ms"],
            f"{host}.offset_ms",
        )

        uncertainty = require_integer(
            values["uncertainty_ms"],
            f"{host}.uncertainty_ms",
        )

        if uncertainty < 0:
            raise ValueError(
                "Uncertainty cannot be negative"
            )

    return calibration, valid_from, valid_until


def reconstruct(
    record,
    calibration,
    valid_from,
    valid_until,
):

    if not isinstance(record, dict):
        raise ValueError("Expected JSON object")

    for field in (
        "timestamp",
        "host",
        "service",
        "request_id",
        "event",
    ):

        if not isinstance(record.get(field), str):
            raise ValueError(
                f"Missing or invalid field: {field}"
            )

    normalized = parse_timestamp(
        record["timestamp"]
    )

    host = record["host"]

    if host not in calibration["hosts"]:
        raise ValueError(
            f"No calibration for host: {host}"
        )

    clock = calibration["hosts"][host]

    offset_ms = clock["offset_ms"]
    uncertainty_ms = clock["uncertainty_ms"]

    estimated = normalized - timedelta(
        milliseconds=offset_ms
    )

    uncertainty = timedelta(
        milliseconds=uncertainty_ms
    )

    earliest = estimated - uncertainty
    latest = estimated + uncertainty

    if (
        earliest < valid_from
        or latest > valid_until
    ):
        raise ValueError(
            "Estimated interval outside calibration window"
        )

    return {
        "record": record,
        "normalized_timestamp": format_timestamp(
            normalized
        ),
        "estimated_timestamp": format_timestamp(
            estimated
        ),
        "earliest_timestamp": format_timestamp(
            earliest
        ),
        "latest_timestamp": format_timestamp(
            latest
        ),
        "clock_offset_ms": offset_ms,
        "uncertainty_ms": uncertainty_ms,
        "reference": calibration["reference"],
    }


def main():

    parser = argparse.ArgumentParser(
        description="Reconstruct calibrated event times."
    )

    parser.add_argument(
        "sources",
        nargs="+",
        type=Path,
    )

    parser.add_argument(
        "--calibration",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--output",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--rejected",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--request",
    )

    args = parser.parse_args()

    paths = [
        *args.sources,
        args.calibration,
        args.output,
        args.rejected,
    ]

    resolved = [path.resolve() for path in paths]

    if len(resolved) != len(set(resolved)):
        parser.error(
            "Input and output paths must be distinct"
        )

    accepted = 0
    rejected = 0
    skipped = 0

    try:

        calibration, start, end = load_calibration(
            args.calibration
        )

        with (
            args.output.open(
                "x",
                encoding="utf-8",
            ) as output,
            args.rejected.open(
                "x",
                encoding="utf-8",
            ) as rejected_output,
        ):

            for path in args.sources:

                with path.open("rb") as source:

                    for number, raw in enumerate(
                        source,
                        start=1,
                    ):

                        try:

                            record = json.loads(
                                raw.decode("utf-8")
                            )

                            if not isinstance(record, dict):
                                raise ValueError(
                                    "Expected JSON object"
                                )

                            request_id = record.get(
                                "request_id"
                            )

                            if not isinstance(
                                request_id,
                                str,
                            ):
                                raise ValueError(
                                    "Missing request identifier"
                                )

                            if (
                                args.request
                                and request_id != args.request
                            ):
                                skipped += 1
                                continue

                            result = reconstruct(
                                record,
                                calibration,
                                start,
                                end,
                            )

                            result["source_file"] = str(path)
                            result["source_line"] = number

                            output.write(
                                json.dumps(result) + "\n"
                            )

                            accepted += 1

                        except (
                            UnicodeDecodeError,
                            ValueError,
                            TypeError,
                            KeyError,
                            OverflowError,
                        ) as error:

                            rejected += 1

                            rejected_output.write(
                                json.dumps({
                                    "source_file": str(path),
                                    "source_line": number,
                                    "reason": str(error),
                                    "raw_hex": raw.hex(),
                                }) + "\n"
                            )

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        OverflowError,
    ) as error:

        print(
            f"Reconstruction failed: {error}",
            file=sys.stderr,
        )

        return 2

    print(f"Accepted records: {accepted}")
    print(f"Rejected records: {rejected}")
    print(f"Excluded by request filter: {skipped}")
    print(f"Derived evidence: {args.output}")

    return 1 if rejected else 0


if __name__ == "__main__":
    raise SystemExit(main())
