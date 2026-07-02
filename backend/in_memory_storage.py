"""A minimal in-memory storage backend for orders.

Data lives only in a process-local dict, so it resets whenever the
server restarts. This is intentional for this project: the focus is on
TDD and API design, not persistence.
"""


class InMemoryStorage:
    """Implements the storage interface expected by OrderTracker."""

    def __init__(self):
        self._orders = {}

    def get_order(self, order_id):
        """Return a copy of the order dict, or None if it doesn't exist."""
        order = self._orders.get(order_id)
        return dict(order) if order is not None else None

    def save_order(self, order):
        """Insert or overwrite an order, keyed by its order_id."""
        self._orders[order["order_id"]] = dict(order)

    def list_orders(self):
        """Return copies of all stored orders, in insertion order."""
        return [dict(order) for order in self._orders.values()]

    def clear(self):
        """Remove all orders. Handy for resetting state between tests."""
        self._orders.clear()
