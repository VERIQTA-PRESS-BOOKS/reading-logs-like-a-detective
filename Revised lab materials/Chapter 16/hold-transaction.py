def reserve_inventory(pool, payment_client, product_id):
    with pool.connection() as conn:
        with conn.transaction():
            conn.execute(
                """
                UPDATE inventory
                SET reserved = reserved + 1
                WHERE product_id = %s
                """,
                (product_id,),
            )

            payment_client.authorize(
                product_id=product_id,
                timeout=120,
            )