#!/usr/bin/env python3

import argparse
import json
import shutil
import subprocess

from pathlib import Path
from statistics import median
from time import perf_counter

from validate_jsonl import (
    validate_record,
    reject_constant,
)


PATTERN = '"request_id":"req-8607"'


def command_search(command):

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode not in (0, 1):
        raise RuntimeError(
            result.stderr.strip()
        )

    return int(result.stdout.strip() or "0")


def python_literal(source):

    pattern = PATTERN.encode("utf-8")

    with source.open("rb") as stream:

        return sum(
            pattern in line
            for line in stream
        )


def python_structured(source):

    matches = 0
    rejected = 0

    with source.open("rb") as stream:

        for raw in stream:

            try:

                record = json.loads(
                    raw.decode("utf-8"),
                    parse_constant=reject_constant,
                )

                validate_record(record)

            except (
                UnicodeDecodeError,
                ValueError,
            ):

                rejected += 1
                continue

            if record["request_id"] == "req-8607":
                matches += 1

    return matches, rejected


def benchmark(name, operation, repeats):

    durations = []
    results = []

    for _ in range(repeats):

        start = perf_counter()

        result = operation()

        durations.append(
            perf_counter() - start
        )

        results.append(result)

    if any(
        result != results[0]
        for result in results
    ):
        raise RuntimeError(
            f"Inconsistent results: {name}"
        )

    print(
        f"{name:20} "
        f"median={median(durations):.6f}s "
        f"result={results[0]}"
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "source",
        type=Path,
    )

    parser.add_argument(
        "--repeats",
        type=int,
        default=3,
    )

    args = parser.parse_args()

    if args.repeats < 1:
        parser.error(
            "--repeats must be positive"
        )

    source = args.source

    if shutil.which("grep"):

        benchmark(
            "grep fixed string",
            lambda: command_search([
                "grep",
                "-cF",
                PATTERN,
                str(source),
            ]),
            args.repeats,
        )

    if shutil.which("rg"):

        benchmark(
            "ripgrep fixed string",
            lambda: command_search([
                "rg",
                "-c",
                "-F",
                PATTERN,
                str(source),
            ]),
            args.repeats,
        )

    benchmark(
        "Python literal",
        lambda: python_literal(source),
        args.repeats,
    )

    benchmark(
        "Python structured",
        lambda: python_structured(source),
        args.repeats,
    )


if __name__ == "__main__":
    main()
