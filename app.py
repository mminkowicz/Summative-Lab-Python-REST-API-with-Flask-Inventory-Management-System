"""
Flask REST API for the Inventory Management System.
Provides CRUD endpoints plus an external API lookup route.
"""

from flask import Flask, request, jsonify
from inventory_data import inventory, get_next_id
from external_api import fetch_product_by_barcode, search_products_by_name

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _find_item(item_id: int):
    """Return the inventory item with the given ID, or None."""
    return next((item for item in inventory if item["id"] == item_id), None)


# ---------------------------------------------------------------------------
# CRUD Endpoints
# ---------------------------------------------------------------------------

@app.route("/inventory", methods=["GET"])
def get_all_items():
    """GET /inventory - return every item in the inventory."""
    return jsonify(inventory), 200


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_item(item_id):
    """GET /inventory/<id> - return a single item by ID."""
    item = _find_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404
    return jsonify(item), 200


@app.route("/inventory", methods=["POST"])
def create_item():
    """POST /inventory - add a new item to the inventory."""
    data = request.get_json()
    if not data or "product_name" not in data:
        return jsonify({"error": "product_name is required"}), 400

    new_item = {
        "id": get_next_id(),
        "barcode": data.get("barcode", ""),
        "product_name": data["product_name"],
        "brands": data.get("brands", ""),
        "categories": data.get("categories", ""),
        "ingredients_text": data.get("ingredients_text", ""),
        "quantity": data.get("quantity", ""),
        "price": data.get("price", 0.0),
        "stock": data.get("stock", 0),
    }
    inventory.append(new_item)
    return jsonify(new_item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_item(item_id):
    """PATCH /inventory/<id> - update fields on an existing item."""
    item = _find_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "No update data provided"}), 400

    updatable = [
        "barcode", "product_name", "brands", "categories",
        "ingredients_text", "quantity", "price", "stock",
    ]
    for field in updatable:
        if field in data:
            item[field] = data[field]

    return jsonify(item), 200


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    """DELETE /inventory/<id> - remove an item from the inventory."""
    item = _find_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404

    inventory.remove(item)
    return jsonify({"message": f"Item {item_id} deleted"}), 200


# ---------------------------------------------------------------------------
# External API Routes
# ---------------------------------------------------------------------------

@app.route("/inventory/lookup/barcode/<barcode>", methods=["GET"])
def lookup_barcode(barcode):
    """Fetch product details from OpenFoodFacts by barcode."""
    product = fetch_product_by_barcode(barcode)
    if product is None:
        return jsonify({"error": "Product not found on OpenFoodFacts"}), 404
    return jsonify(product), 200


@app.route("/inventory/lookup/search", methods=["GET"])
def lookup_search():
    """Search OpenFoodFacts by product name (query param ?name=...)."""
    name = request.args.get("name", "")
    if not name:
        return jsonify({"error": "Query parameter 'name' is required"}), 400
    results = search_products_by_name(name)
    return jsonify(results), 200


@app.route("/inventory/import/<barcode>", methods=["POST"])
def import_from_api(barcode):
    """
    Fetch a product from OpenFoodFacts by barcode and add it to inventory.
    Accepts optional price and stock in the JSON body.
    """
    product = fetch_product_by_barcode(barcode)
    if product is None:
        return jsonify({"error": "Product not found on OpenFoodFacts"}), 404

    data = request.get_json(silent=True) or {}
    new_item = {
        "id": get_next_id(),
        **product,
        "price": data.get("price", 0.0),
        "stock": data.get("stock", 0),
    }
    inventory.append(new_item)
    return jsonify(new_item), 201


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
