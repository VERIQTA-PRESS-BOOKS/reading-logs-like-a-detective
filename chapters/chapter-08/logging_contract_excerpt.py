"""Illustrative code excerpt, not the verified deployed application revision."""

def reserve_and_record(client, logger, order_id):
    logger.info('inventory_reservation_initiated', extra={'order_id':order_id})
    result = client.reserve(order_id)
    # This log runs only if reserve() returns and control reaches this line.
    logger.info('inventory_response_received', extra={'order_id':order_id})
    return result
