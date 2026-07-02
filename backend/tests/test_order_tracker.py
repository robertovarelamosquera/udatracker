"""Unit tests for backend.order_tracker.OrderTracker.

These tests use a mocked storage object so the OrderTracker logic is
verified in complete isolation from any real persistence mechanism.
"""

import pytest


# ----------------------------------------------------------------------
# add_order
# ----------------------------------------------------------------------
def test_add_order_successfully(order_tracker, mock_storage):
    """Tests adding a new order with default 'pending' status."""
    order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")

    # We expect save_order to be called once
    mock_storage.save_order.assert_called_once()


def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
    """Tests that adding an order with a duplicate ID raises a ValueError."""
    # Simulate that the storage finds an existing order
    mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}
    with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
        order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")


def test_add_order_with_explicit_status(order_tracker, mock_storage):
    """An explicit, valid status should override the 'pending' default."""
    order = order_tracker.add_order("ORD002", "Mouse", 2, "CUST002", status="shipped")
    assert order["status"] == "shipped"
    mock_storage.save_order.assert_called_once_with(order)


def test_add_order_invalid_quantity_raises(order_tracker):
    """A non-positive quantity should be rejected."""
    with pytest.raises(ValueError, match="quantity"):
        order_tracker.add_order("ORD003", "Keyboard", 0, "CUST003")


def test_add_order_missing_item_name_raises(order_tracker):
    """An empty item_name should be rejected."""
    with pytest.raises(ValueError, match="item_name"):
        order_tracker.add_order("ORD004", "", 1, "CUST004")


def test_add_order_invalid_initial_status_raises(order_tracker, mock_storage):
    """An unrecognized status string should be rejected."""
    with pytest.raises(ValueError, match="Invalid status"):
        order_tracker.add_order("ORD005", "Monitor", 1, "CUST005", status="archived")
    # Should fail validation before ever touching storage
    mock_storage.save_order.assert_not_called()


# ----------------------------------------------------------------------
# get_order_by_id
# ----------------------------------------------------------------------
def test_get_order_by_id_existing(order_tracker, mock_storage):
    """Fetching an existing order should return its stored data."""
    expected = {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1,
                "customer_id": "CUST001", "status": "pending"}
    mock_storage.get_order.return_value = expected

    result = order_tracker.get_order_by_id("ORD001")

    assert result == expected
    mock_storage.get_order.assert_called_once_with("ORD001")


def test_get_order_by_id_nonexistent_returns_none(order_tracker, mock_storage):
    """Fetching a nonexistent order should return None, not raise."""
    mock_storage.get_order.return_value = None
    assert order_tracker.get_order_by_id("DOES_NOT_EXIST") is None


def test_get_order_by_id_empty_id_raises(order_tracker):
    """An empty order_id should raise before hitting storage."""
    with pytest.raises(ValueError, match="order_id"):
        order_tracker.get_order_by_id("")


# ----------------------------------------------------------------------
# update_order_status
# ----------------------------------------------------------------------
def test_update_order_status_success(order_tracker, mock_storage):
    """A valid status change on an existing order should succeed and save."""
    mock_storage.get_order.return_value = {
        "order_id": "ORD001", "item_name": "Laptop", "quantity": 1,
        "customer_id": "CUST001", "status": "pending",
    }

    updated = order_tracker.update_order_status("ORD001", "shipped")

    assert updated["status"] == "shipped"
    mock_storage.save_order.assert_called_once_with(updated)


def test_update_order_status_invalid_status_fails_fast(order_tracker, mock_storage):
    """An invalid new_status should raise without ever reading storage."""
    with pytest.raises(ValueError, match="Invalid status"):
        order_tracker.update_order_status("ORD001", "not_a_real_status")
    mock_storage.get_order.assert_not_called()


def test_update_order_status_nonexistent_order_raises(order_tracker, mock_storage):
    """Updating a non-existent order should raise ValueError."""
    mock_storage.get_order.return_value = None
    with pytest.raises(ValueError, match="does not exist"):
        order_tracker.update_order_status("GHOST", "shipped")


def test_update_order_status_empty_id_raises(order_tracker):
    """An empty order_id should raise before any status validation."""
    with pytest.raises(ValueError, match="order_id"):
        order_tracker.update_order_status("", "shipped")


def test_update_order_status_does_not_mutate_original_dict(order_tracker, mock_storage):
    """The dict returned by storage.get_order should not be mutated in place."""
    original = {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1,
                "customer_id": "CUST001", "status": "pending"}
    mock_storage.get_order.return_value = original

    order_tracker.update_order_status("ORD001", "shipped")

    assert original["status"] == "pending"


# ----------------------------------------------------------------------
# list_all_orders
# ----------------------------------------------------------------------
def test_list_all_orders_empty(order_tracker, mock_storage):
    """An empty storage should yield an empty list."""
    mock_storage.list_orders.return_value = []
    assert order_tracker.list_all_orders() == []


def test_list_all_orders_multiple(order_tracker, mock_storage):
    """All stored orders should be returned, regardless of order."""
    orders = [
        {"order_id": "ORD001", "status": "pending"},
        {"order_id": "ORD002", "status": "shipped"},
    ]
    mock_storage.list_orders.return_value = orders
    result = order_tracker.list_all_orders()
    assert len(result) == 2
    assert {o["order_id"] for o in result} == {"ORD001", "ORD002"}


# ----------------------------------------------------------------------
# list_orders_by_status
# ----------------------------------------------------------------------
def test_list_orders_by_status_some_match(order_tracker, mock_storage):
    """Only orders matching the given status should be returned."""
    mock_storage.list_orders.return_value = [
        {"order_id": "ORD001", "status": "pending"},
        {"order_id": "ORD002", "status": "shipped"},
        {"order_id": "ORD003", "status": "shipped"},
    ]
    result = order_tracker.list_orders_by_status("shipped")
    assert {o["order_id"] for o in result} == {"ORD002", "ORD003"}


def test_list_orders_by_status_none_match(order_tracker, mock_storage):
    """If no orders match, an empty list should be returned."""
    mock_storage.list_orders.return_value = [{"order_id": "ORD001", "status": "pending"}]
    assert order_tracker.list_orders_by_status("delivered") == []


def test_list_orders_by_status_empty_storage(order_tracker, mock_storage):
    """Filtering an empty storage should return an empty list, not raise."""
    mock_storage.list_orders.return_value = []
    assert order_tracker.list_orders_by_status("pending") == []


def test_list_orders_by_status_empty_status_raises(order_tracker):
    """An empty status string should raise ValueError."""
    with pytest.raises(ValueError):
        order_tracker.list_orders_by_status("")


def test_list_orders_by_status_invalid_status_raises(order_tracker):
    """A status that isn't one of the recognized values should raise."""
    with pytest.raises(ValueError, match="Invalid status"):
        order_tracker.list_orders_by_status("archived")
