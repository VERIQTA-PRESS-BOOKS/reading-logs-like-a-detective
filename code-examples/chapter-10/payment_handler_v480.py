def process_payment(pool, payment):
    connection = pool.acquire()
    try:
        result = execute_payment(
            connection, payment
        )
    except DatabaseOperationError:
        return {"status": 503}
    pool.release(connection)
    return result
