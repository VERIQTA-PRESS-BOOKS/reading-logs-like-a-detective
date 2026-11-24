"""VERIQTA Chapter 1: executable illustration of a timeout observation boundary.

The InventoryClient is a test double; no network service is contacted.
The printed book's Listing 1.1 remains explicitly illustrative.
"""
import logging

logger = logging.getLogger("orders-api")

class InventoryTimeout(TimeoutError):
    """An illustrative local client timeout, not a diagnosis of remote health."""

class InventoryClient:
    def get_product(self, product_id: str, timeout: float):
        raise InventoryTimeout(f"request exceeded {timeout}s deadline")

inventory_client = InventoryClient()

def retrieve_inventory(product_id: str, request_id: str):
    try:
        return inventory_client.get_product(product_id, timeout=2.0)
    except InventoryTimeout:
        logger.error(
            'request_id=%s dependency=inventory-service message="request timed out"',
            request_id,
        )
        raise

def retrieve_order(order_id: str):
    order = {"order_id": order_id}  # Stub for the separate illustrative snippet
    logger.info("order retrieved order_id=%s", order_id)
    return order

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        retrieve_inventory("item-1", "req-demo")
    except InventoryTimeout:
        print("Observed timeout from test double; remote service state is unknown.")
    retrieve_order("order-demo")
