import runpy
from pathlib import Path


class PoolExhausted(Exception):
    pass


class Connection:
    def __init__(self, connection_id):
        self.connection_id = connection_id

    def execute(self, query, parameters):
        # No real database is contacted.
        return None


class ConnectionPool:
    def __init__(self, capacity):
        self.capacity = capacity
        self.available = [
            Connection(f"conn-{i + 1:02d}")
            for i in range(capacity)
        ]
        self.checked_out = {}

    def acquire(self, timeout=2):
        if not self.available:
            # Model an acquisition deadline without sleeping.
            raise PoolExhausted(
                "connection acquisition timed out"
            )

        connection = self.available.pop(0)
        self.checked_out[
            connection.connection_id
        ] = connection

        return connection

    def release(self, connection):
        owned = self.checked_out.pop(
            connection.connection_id
        )
        self.available.append(owned)

    def snapshot(self):
        return (
            len(self.checked_out),
            len(self.available),
        )


class Inventory:
    def __init__(self, should_fail):
        self.should_fail = should_fail

    def check(self, product_id):
        if self.should_fail:
            raise TimeoutError(
                "inventory response deadline exceeded"
            )

        return True


def corrected_handler(pool, inventory, product_id):
    connection = pool.acquire(timeout=2)

    try:
        try:
            inventory.check(product_id)
        except TimeoutError:
            return {"status": 502}

        connection.execute(
            "INSERT INTO orders (product_id) VALUES (%s)",
            (product_id,),
        )

        return {"status": 201}

    finally:
        pool.release(connection)


def dispatch(handler, pool, should_fail):
    inventory = Inventory(should_fail)

    try:
        result = handler(
            pool,
            inventory,
            "PRODUCT-001",
        )
        return result["status"]

    except PoolExhausted:
        return 503


def run_scenario(name, handler):
    pool = ConnectionPool(capacity=3)

    # Three dependency failures followed by
    # two successful dependency conditions.
    conditions = [True, True, True, False, False]

    print(f"\n{name}")
    print("Request | Dependency | HTTP | In use | Available")

    results = []

    for number, should_fail in enumerate(conditions, 1):
        status = dispatch(
            handler,
            pool,
            should_fail,
        )

        in_use, available = pool.snapshot()
        dependency = (
            "timeout" if should_fail else "healthy"
        )

        print(
            f"{number:>7} | "
            f"{dependency:<10} | "
            f"{status:>4} | "
            f"{in_use:>6} | "
            f"{available:>9}"
        )

        results.append(
            (status, in_use, available)
        )

    return results


def main():
    source = Path("working/orders_handler.py")

    defective_handler = runpy.run_path(
        str(source)
    )["create_order"]

    defective = run_scenario(
        "DEFECTIVE HANDLER",
        defective_handler,
    )

    corrected = run_scenario(
        "CORRECTED HANDLER",
        corrected_handler,
    )

    assert defective == [
        (502, 1, 2),
        (502, 2, 1),
        (502, 3, 0),
        (503, 3, 0),
        (503, 3, 0),
    ]

    assert corrected == [
        (502, 0, 3),
        (502, 0, 3),
        (502, 0, 3),
        (201, 0, 3),
        (201, 0, 3),
    ]

    print("\nAll reproduction assertions passed.")


if __name__ == "__main__":
    main()
