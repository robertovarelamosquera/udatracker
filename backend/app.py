"""Flask application exposing the OrderTracker as a REST API.

Routes are intentionally thin: they parse the request, call into
OrderTracker, and translate the result (or ValueError) into a JSON
response with the appropriate HTTP status code. All business rules live
in order_tracker.py, not here.
"""

from flask import Flask, jsonify, render_template, request

from backend.in_memory_storage import InMemoryStorage
from backend.order_tracker import OrderTracker

app = Flask(__name__)

# A single process-wide storage + tracker instance backs the whole app.
storage = InMemoryStorage()
tracker = OrderTracker(storage)


# ----------------------------------------------------------------------
# Frontend
# ----------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


# ----------------------------------------------------------------------
# API: Create
# ----------------------------------------------------------------------
@app.route("/api/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    try:
        order = tracker.add_order(
            order_id=data.get("order_id"),
            item_name=data.get("item_name"),
            quantity=data.get("quantity"),
            customer_id=data.get("customer_id"),
            status=data.get("status", "pending"),
        )
        return jsonify(order), 201
    except ValueError as e:
        message = str(e)
        status_code = 409 if "already exists" in message else 400
        return jsonify({"error": message}), status_code


# ----------------------------------------------------------------------
# API: Read (single order)
# ----------------------------------------------------------------------
@app.route("/api/orders/<order_id>", methods=["GET"])
def get_order(order_id):
    try:
        order = tracker.get_order_by_id(order_id)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    if order is None:
        return jsonify({"error": f"Order with ID '{order_id}' not found."}), 404
    return jsonify(order), 200


# ----------------------------------------------------------------------
# API: Update status
# ----------------------------------------------------------------------
@app.route("/api/orders/<order_id>/status", methods=["PUT"])
def update_order_status(order_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("new_status")
    try:
        order = tracker.update_order_status(order_id, new_status)
        return jsonify(order), 200
    except ValueError as e:
        message = str(e)
        status_code = 404 if "does not exist" in message else 400
        return jsonify({"error": message}), status_code


# ----------------------------------------------------------------------
# API: List all / filter by status
# ----------------------------------------------------------------------
@app.route("/api/orders", methods=["GET"])
def list_orders():
    status = request.args.get("status")
    if status:
        try:
            orders = tracker.list_orders_by_status(status)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
    else:
        orders = tracker.list_all_orders()
    return jsonify(orders), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
