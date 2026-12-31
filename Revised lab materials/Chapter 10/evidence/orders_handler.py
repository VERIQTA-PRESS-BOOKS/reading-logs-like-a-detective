
def create_order(pool, inventory, order):
    """
    Simplified source excerpt.

    Pool and inventory interfaces are application-specific.
    """

    with pool.connection(timeout=0.5) as connection:

        with connection.transaction():

            connection.execute(
                "SELECT 1"
            )

            availability = inventory.check(
                order["product_id"],
                timeout=8.0
            )

            if not availability:
                return {"error": "unavailable"}, 409

            connection.execute(
                """
                INSERT INTO orders (product_id, quantity)
                VALUES (%s, %s)
                """,
                (
                    order["product_id"],
                    order["quantity"]
                )
            )

    return {"status": "created"}, 201
