def create_order(order, pool, inventory):
    with pool.connection(timeout=0.5) as connection:
        with connection.transaction():
            availability = inventory.check(
                order.product_id,
                timeout=8,
            )

            if not availability:
                return {"status": "unavailable"}, 409

            save_order(connection, order)

    return {"status": "created"}, 201