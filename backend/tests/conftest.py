"""Shared pytest fixtures for OrderTracker unit tests and Flask API tests."""

from unittest.mock import MagicMock

import pytest

from backend.app import app as flask_app
from backend.app import storage as app_storage
from backend.order_tracker import OrderTracker


@pytest.fixture
def mock_storage():
    """A mock storage object with sensible default return values.

    By default, get_order() returns None (no existing order) and
    list_orders() returns an empty list, so tests only need to override
    what's relevant to the scenario they're testing.
    """
    storage = MagicMock()
    storage.get_order.return_value = None
    storage.list_orders.return_value = []
    return storage


@pytest.fixture
def order_tracker(mock_storage):
    """An OrderTracker wired up to the mock storage, for unit tests."""
    return OrderTracker(mock_storage)


@pytest.fixture
def client():
    """A Flask test client backed by the app's real in-memory storage.

    Storage is cleared before each test so tests don't leak state into
    one another.
    """
    flask_app.config["TESTING"] = True
    app_storage.clear()
    with flask_app.test_client() as test_client:
        yield test_client
    app_storage.clear()
