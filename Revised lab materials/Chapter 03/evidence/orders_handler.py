def create_order(pool, inventory, product_id):
    connection = pool.acquire(timeout=2)

    try:
        inventory.check(product_id)

    except TimeoutError:
        return {"status": 502}

    connection.execute(
        "INSERT INTO orders (product_id) VALUES (%s)",
        (product_id,),
    )

    pool.release(connection)

    return {"status": 201}
