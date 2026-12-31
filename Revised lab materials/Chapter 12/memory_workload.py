#!/usr/bin/env python3

import argparse
import json
import os
import sys
import time

from datetime import datetime, timezone


MIB = 1024 * 1024
BLOCK_SIZE = 4 * MIB
BLOCK_COUNT = 40


def emit(level, event, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z"),
        "level": level,
        "service": "veriqta-lab12",
        "event": event,
        "pid": os.getpid(),
        **fields,
    }

    print(
        json.dumps(record, separators=(",", ":")),
        flush=True,
    )


def current_cgroup():
    with open(
        "/proc/self/cgroup",
        encoding="utf-8",
    ) as file:

        for line in file:
            if line.startswith("0::"):
                return line.strip().split("::", 1)[1]

    raise RuntimeError("cgroup v2 membership not found")


def validate_boundary():
    group = current_cgroup()

    if not group.startswith("/"):
        raise RuntimeError("invalid cgroup path")

    path = "/sys/fs/cgroup" + group

    with open(
        path + "/memory.max",
        encoding="utf-8",
    ) as file:
        limit = file.read().strip()

    with open(
        path + "/memory.swap.max",
        encoding="utf-8",
    ) as file:
        swap_limit = file.read().strip()

    if limit == "max" or int(limit) > 96 * MIB:
        raise RuntimeError(
            "required memory boundary is unavailable"
        )

    if swap_limit != "0":
        raise RuntimeError(
            "laboratory requires zero cgroup swap"
        )

    emit(
        "INFO",
        "resource_boundary_verified",
        cgroup=group,
        memory_max_bytes=int(limit),
        memory_swap_max_bytes=int(swap_limit),
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=("retain", "bounded"),
        required=True,
    )

    args = parser.parse_args()

    validate_boundary()

    retained = []
    checksum = 0

    emit(
        "INFO",
        "workload_started",
        mode=args.mode,
        block_count=BLOCK_COUNT,
        block_size_bytes=BLOCK_SIZE,
    )

    for index in range(1, BLOCK_COUNT + 1):

        emit(
            "INFO",
            "allocation_started",
            block=index,
        )

        block = bytearray(BLOCK_SIZE)

        # Touch the allocated pages.
        for offset in range(0, BLOCK_SIZE, 4096):
            block[offset] = index

        checksum += block[0]

        if args.mode == "retain":
            retained.append(block)

        emit(
            "INFO",
            "allocation_completed",
            block=index,
            processed_mib=index * 4,
            retained_mib=len(retained) * 4,
        )

        del block

        time.sleep(0.15)

    emit(
        "INFO",
        "workload_completed",
        mode=args.mode,
        processed_mib=BLOCK_COUNT * 4,
        checksum=checksum,
    )

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())

    except Exception as exc:
        emit(
            "ERROR",
            "workload_failed",
            error_type=type(exc).__name__,
            message=str(exc),
        )
        sys.exit(1)