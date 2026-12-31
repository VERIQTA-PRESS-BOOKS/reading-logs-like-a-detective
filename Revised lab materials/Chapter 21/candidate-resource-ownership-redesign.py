def create_order(order, pool, inventory):
    availability = inventory.check(
        order.product_id,
        timeout=2,
    )

    if not availability:
        return {"status": "unavailable"}, 409

    with pool.connection(timeout=0.5) as connection:
        with connection.transaction():
            save_order(connection, order)

    return {"status": "created"}, 201