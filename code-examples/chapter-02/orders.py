# Listing 2.1: success logged before persistence.
# These excerpts rely on the hypothetical application's logger and insert_order.


def save_order(connection, order):
    logger.info("Order saved")
    insert_order(connection, order)
    connection.commit()
    return order.id


# Revised version. Copy either version on its own.
def save_order(connection, order):
    logger.info("Order persistence started")
    insert_order(connection, order)
    connection.commit()
    logger.info("Order transaction committed")
    return order.id
