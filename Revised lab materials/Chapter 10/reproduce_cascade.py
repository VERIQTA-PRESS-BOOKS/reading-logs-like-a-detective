
#!/usr/bin/env python3

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, BoundedSemaphore, Event


CAPACITY = 4
ACQUIRE_TIMEOUT = 0.05


def run_experiment(hold_during_remote):

    pool = BoundedSemaphore(CAPACITY)

    ready = Barrier(CAPACITY + 1)
    remote_completed = Event()

    def slow_request():

        acquired = False

        try:

            if hold_during_remote:

                pool.acquire()
                acquired = True

            ready.wait(timeout=5)

            if not remote_completed.wait(timeout=5):

                raise TimeoutError(
                    "Experiment synchronization failed"
                )

            if not acquired:

                pool.acquire()
                acquired = True

            # Simulated database operation.
            return "completed"

        finally:

            if acquired:
                pool.release()

    with ThreadPoolExecutor(
        max_workers=CAPACITY
    ) as executor:

        futures = [
            executor.submit(slow_request)
            for _ in range(CAPACITY)
        ]

        probe_acquired = False

        try:

            # All slow requests have reached
            # their simulated remote wait.
            ready.wait(timeout=5)

            probe_acquired = pool.acquire(
                timeout=ACQUIRE_TIMEOUT
            )

            if probe_acquired:
                pool.release()

        finally:

            # Allow waiting operations to finish.
            remote_completed.set()

        completed = sum(
            future.result(timeout=5) == "completed"
            for future in futures
        )

    return {
        "pool_capacity": CAPACITY,
        "hold_during_remote": hold_during_remote,
        "probe_acquired": probe_acquired,
        "completed_background_requests": completed
    }


def main():

    design_a = run_experiment(
        hold_during_remote=True
    )

    design_b = run_experiment(
        hold_during_remote=False
    )

    print("DESIGN A")
    print(design_a)

    print()
    print("DESIGN B")
    print(design_b)

    assert design_a["probe_acquired"] is False
    assert design_b["probe_acquired"] is True

    assert design_a[
        "completed_background_requests"
    ] == CAPACITY

    assert design_b[
        "completed_background_requests"
    ] == CAPACITY

    print()
    print("Model assertions passed.")


if __name__ == "__main__":

    main()
