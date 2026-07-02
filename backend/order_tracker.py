"""Core business logic for the Order Tracker application.

This module is intentionally framework-agnostic: it knows nothing about
Flask, HTTP, or JSON. It only knows how to validate and manipulate order
records, delegating all persistence to a `storage` object that implements:

    get_order(order_id) -> dict | None
    save_order(order: dict) -> None
    list_orders() -> list[dict]
"""

VALID_STATUSES = {"pending", "processing", "shipped", "delivered", "cancelled"}
DEFAULT_STATUS = "pending"


class OrderTracker:
    """Manages the lifecycle of orders, backed by a pluggable storage object."""

    def __init__(self, storage):
        self.storage = storage

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    def add_order(self, order_id, item_name, quantity, customer_id, status=DEFAULT_STATUS):
        """Create a new order.

        Raises:
            ValueError: if any field is invalid, or an order with the same
                order_id already exists.
        """
        self._validate_non_empty_str(order_id, "order_id")
        self._validate_non_empty_str(item_name, "item_name")
        self._validate_non_empty_str(customer_id, "customer_id")
        self._validate_quantity(quantity)
        self._validate_status(status)

        if self.storage.get_order(order_id) is not None:
            raise ValueError(f"Order with ID '{order_id}' already exists.")

        order = {
            "order_id": order_id,
            "item_name": item_name,
            "quantity": quantity,
            "customer_id": customer_id,
            "status": status,
        }
        self.storage.save_order(order)
        return order

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    def get_order_by_id(self, order_id):
        """Return the order dict for order_id, or None if it does not exist.

        Raises:
            ValueError: if order_id is empty.
        """
        self._validate_non_empty_str(order_id, "order_id")
        return self.storage.get_order(order_id)

    def list_all_orders(self):
        """Return a list of all orders currently in storage."""
        return self.storage.list_orders()

    def list_orders_by_status(self, status):
        """Return only the orders matching the given status.

        Raises:
            ValueError: if status is empty or not a recognized status.
        """
        self._validate_non_empty_str(status, "status")
        self._validate_status(status)
        return [order for order in self.storage.list_orders() if order["status"] == status]

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update_order_status(self, order_id, new_status):
        """Update the status of an existing order and return the updated order.

        Validation order matters: we validate order_id and new_status BEFORE
        touching storage, so an invalid status fails fast without an
        unnecessary storage read.

        Raises:
            ValueError: if order_id is empty, new_status is invalid, or the
                order does not exist.
        """
        self._validate_non_empty_str(order_id, "order_id")
        self._validate_status(new_status)

        existing_order = self.storage.get_order(order_id)
        if existing_order is None:
            raise ValueError(f"Order with ID '{order_id}' does not exist.")

        # Don't mutate the dict returned by storage in place; copy first.
        updated_order = dict(existing_order)
        updated_order["status"] = new_status
        self.storage.save_order(updated_order)
        return updated_order

    # ------------------------------------------------------------------
    # Internal validation helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _validate_non_empty_str(value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string.")

    @staticmethod
    def _validate_quantity(quantity):
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("quantity must be a positive integer.")

    @staticmethod
    def _validate_status(status):
        if not isinstance(status, str) or status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{status}'. Must be one of {sorted(VALID_STATUSES)}."
            )
