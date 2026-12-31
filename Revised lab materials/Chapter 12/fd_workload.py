#!/usr/bin/env python3

import errno
import json
import os
import resource


def emit(event, **fields):
    print(
        json.dumps(
            {"event": event, **fields},
            separators=(",", ":"),
        ),
        flush=True,
    )


def main():
    original_soft, hard = resource.getrlimit(
        resource.RLIMIT_NOFILE
    )

    candidates = [32]

    if original_soft != resource.RLIM_INFINITY:
        candidates.append(original_soft)

    if hard != resource.RLIM_INFINITY:
        candidates.append(hard)

    target = min(candidates)

    if target < 8:
        raise RuntimeError(
            "existing descriptor limit is too low"
        )

    resource.setrlimit(
        resource.RLIMIT_NOFILE,
        (target, hard),
    )

    descriptors = []

    emit(
        "resource_limit_configured",
        pid=os.getpid(),
        soft_limit=target,
    )

    observed_emfile = False

    try:
        for attempt in range(1, 65):

            try:
                fd = os.open(
                    "/dev/null",
                    os.O_RDONLY,
                )

            except OSError as exc:
                emit(
                    "descriptor_allocation_failed",
                    attempt=attempt,
                    opened=len(descriptors),
                    errno=exc.errno,
                    message=exc.strerror,
                )

                observed_emfile = (
                    exc.errno == errno.EMFILE
                )

                break

            descriptors.append(fd)

    finally:
        for fd in descriptors:
            os.close(fd)

        emit(
            "descriptors_released",
            count=len(descriptors),
        )

    fd = os.open("/dev/null", os.O_RDONLY)

    os.close(fd)

    emit("subsequent_open_succeeded")

    return 0 if observed_emfile else 1


if __name__ == "__main__":
    raise SystemExit(main())