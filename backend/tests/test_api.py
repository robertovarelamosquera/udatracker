"""Integration tests for the Flask API in backend.app.

These tests use Flask's test client to send real HTTP requests through
the routing layer and into the (real, in-memory) OrderTracker, verifying
that the two layers are wired together correctly.
"""

import json


def post_order(client, **overrides):
    payload = {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
    }
    payload.update(overrides)
    return client.post("/api/orders", data=json.dumps(payload), content_type="application/json")


# ----------------------------------------------------------------------
# POST /api/orders
# ----------------------------------------------------------------------
def test_add_order_api_success(client):
    response = post_order(client)
    assert response.status_code == 201
    body = response.get_json()
    assert body["order_id"] == "ORD001"
    assert body["status"] == "pending"


def test_add_order_api_duplicate_returns_409(client):
    post_order(client)
    response = post_order(client)
    assert response.status_code == 409
    assert "error" in response.get_json()


def test_add_order_api_invalid_quantity_returns_400(client):
    response = post_order(client, quantity=0)
    assert response.status_code == 400
    assert "error" in response.get_json()


# ----------------------------------------------------------------------
# GET /api/orders/<order_id>
# ----------------------------------------------------------------------
def test_get_order_api_success(client):
    post_order(client)
    response = client.get("/api/orders/ORD001")
    assert response.status_code == 200
    assert response.get_json()["order_id"] == "ORD001"


def test_get_order_api_not_found_returns_404(client):
    response = client.get("/api/orders/NOPE")
    assert response.status_code == 404
    assert "error" in response.get_json()


# ----------------------------------------------------------------------
# PUT /api/orders/<order_id>/status
# ----------------------------------------------------------------------
def test_update_status_api_success(client):
    post_order(client)
    response = client.put(
        "/api/orders/ORD001/status",
        data=json.dumps({"new_status": "shipped"}),
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.get_json()["status"] == "shipped"


def test_update_status_api_invalid_status_returns_400(client):
    post_order(client)
    response = client.put(
        "/api/orders/ORD001/status",
        data=json.dumps({"new_status": "not_real"}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_update_status_api_not_found_returns_404(client):
    response = client.put(
        "/api/orders/NOPE/status",
        data=json.dumps({"new_status": "shipped"}),
        content_type="application/json",
    )
    assert response.status_code == 404


# ----------------------------------------------------------------------
# GET /api/orders (list / filter)
# ----------------------------------------------------------------------
def test_list_orders_api_returns_all(client):
    post_order(client)
    post_order(client, order_id="ORD002")
    response = client.get("/api/orders")
    assert response.status_code == 200
    body = response.get_json()
    assert len(body) == 2
    assert {o["order_id"] for o in body} == {"ORD001", "ORD002"}


def test_list_orders_api_filters_by_status(client):
    post_order(client, order_id="ORD001")
    post_order(client, order_id="ORD002")
    client.put(
        "/api/orders/ORD002/status",
        data=json.dumps({"new_status": "shipped"}),
        content_type="application/json",
    )

    response = client.get("/api/orders?status=shipped")
    assert response.status_code == 200
    body = response.get_json()
    assert len(body) == 1
    assert body[0]["order_id"] == "ORD002"


def test_list_orders_api_empty_initially(client):
    response = client.get("/api/orders")
    assert response.status_code == 200
    assert response.get_json() == []
