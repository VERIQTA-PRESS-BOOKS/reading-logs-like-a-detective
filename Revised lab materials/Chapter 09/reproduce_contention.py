from threading import BoundedSemaphore


CAPACITY = 20


def reproduce(refresh_connections):

    pool = BoundedSemaphore(CAPACITY)

    acquired = 0

    try:

        for _ in range(refresh_connections):

            if not pool.acquire(blocking=False):

                raise RuntimeError(
                    "Refresh could not acquire connection"
                )

            acquired += 1

        request_acquired = pool.acquire(
            timeout=0.05
        )

        if request_acquired:

            pool.release()

        return {
            "capacity": CAPACITY,
            "refresh_connections": acquired,
            "request_acquired": request_acquired
        }

    finally:

        for _ in range(acquired):

            pool.release()


monopolized = reproduce(20)
limited = reproduce(5)

print("Monopolized pool:", monopolized)
print("Limited refresh:", limited)

assert monopolized["request_acquired"] is False
assert limited["request_acquired"] is True

print("Model assertions passed.")
