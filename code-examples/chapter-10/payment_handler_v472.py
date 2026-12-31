def process_payment(pool, payment):
    connection = pool.acquire()
    try:
        return execute_payment(
            connection, payment
        )
    except DatabaseOperationError:
        return {"status": 503}
    finally:
        pool.release(connection)
