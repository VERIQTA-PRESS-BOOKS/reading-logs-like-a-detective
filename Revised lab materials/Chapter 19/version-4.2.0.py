def create_order(payload):
    with pool.connection() as connection:
        with connection.transaction():
            order = insert_order(connection, payload)

            response = serialize_response(
                order,
                include_extended_details=True,
            )

    return response