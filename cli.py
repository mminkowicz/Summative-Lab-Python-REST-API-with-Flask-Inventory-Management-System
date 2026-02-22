"""
CLI tool for interacting with the Inventory Management API.
Run the Flask server (app.py) first, then launch this script.
"""

import requests
import sys

API_URL = "http://127.0.0.1:5000"


# ---------------------------------------------------------------------------
# API helper
# ---------------------------------------------------------------------------

def _api(method, path, **kwargs):
    """Make an HTTP request and return the parsed JSON or an error dict."""
    url = f"{API_URL}{path}"
    try:
        resp = getattr(requests, method)(url, timeout=10, **kwargs)
        return resp.json(), resp.status_code
    except requests.ConnectionError:
        return {"error": "Cannot connect to the API. Is the server running?"}, 0
    except Exception as exc:
        return {"error": str(exc)}, 0


# ---------------------------------------------------------------------------
# CLI actions
# ---------------------------------------------------------------------------

def view_all():
    """Display every item in the inventory."""
    data, status = _api("get", "/inventory")
    if status != 200:
        print(f"Error: {data}")
        return
    if not data:
        print("Inventory is empty.")
        return
    print(f"\n{'ID':<5} {'Product Name':<30} {'Brand':<15} {'Price':>8} {'Stock':>6}")
    print("-" * 70)
    for item in data:
        print(
            f"{item['id']:<5} {item['product_name']:<30} "
            f"{item['brands']:<15} ${item['price']:>7.2f} {item['stock']:>5}"
        )
    print()


def view_one():
    """Display a single inventory item by ID."""
    try:
        item_id = int(input("Enter item ID: "))
    except ValueError:
        print("Invalid ID.")
        return
    data, status = _api("get", f"/inventory/{item_id}")
    if status == 404:
        print("Item not found.")
        return
    if status != 200:
        print(f"Error: {data}")
        return
    _print_item(data)


def add_item():
    """Manually add a new product to inventory."""
    product_name = input("Product name: ").strip()
    if not product_name:
        print("Product name is required.")
        return
    brands = input("Brand: ").strip()
    barcode = input("Barcode (optional): ").strip()
    categories = input("Categories (optional): ").strip()
    quantity = input("Quantity/size (e.g. '16 oz'): ").strip()
    try:
        price = float(input("Price: "))
        stock = int(input("Stock count: "))
    except ValueError:
        print("Invalid price or stock value.")
        return

    payload = {
        "product_name": product_name,
        "brands": brands,
        "barcode": barcode,
        "categories": categories,
        "quantity": quantity,
        "price": price,
        "stock": stock,
    }
    data, status = _api("post", "/inventory", json=payload)
    if status == 201:
        print(f"Item added successfully (ID: {data['id']}).")
    else:
        print(f"Error: {data}")


def update_item():
    """Update price or stock of an existing item."""
    try:
        item_id = int(input("Enter item ID to update: "))
    except ValueError:
        print("Invalid ID.")
        return

    print("Leave blank to skip a field.")
    price_input = input("New price: ").strip()
    stock_input = input("New stock: ").strip()

    payload = {}
    if price_input:
        try:
            payload["price"] = float(price_input)
        except ValueError:
            print("Invalid price.")
            return
    if stock_input:
        try:
            payload["stock"] = int(stock_input)
        except ValueError:
            print("Invalid stock value.")
            return

    if not payload:
        print("Nothing to update.")
        return

    data, status = _api("patch", f"/inventory/{item_id}", json=payload)
    if status == 200:
        print("Item updated successfully.")
        _print_item(data)
    elif status == 404:
        print("Item not found.")
    else:
        print(f"Error: {data}")


def delete_item():
    """Remove an inventory item by ID."""
    try:
        item_id = int(input("Enter item ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    confirm = input(f"Delete item {item_id}? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled.")
        return
    data, status = _api("delete", f"/inventory/{item_id}")
    if status == 200:
        print(data["message"])
    elif status == 404:
        print("Item not found.")
    else:
        print(f"Error: {data}")


def search_external():
    """Search OpenFoodFacts by product name."""
    name = input("Search OpenFoodFacts for: ").strip()
    if not name:
        print("Search term is required.")
        return
    data, status = _api("get", "/inventory/lookup/search", params={"name": name})
    if status != 200:
        print(f"Error: {data}")
        return
    if not data:
        print("No results found.")
        return
    print(f"\nFound {len(data)} result(s):\n")
    for i, product in enumerate(data, 1):
        print(f"  {i}. {product['product_name']} — {product['brands']}")
        print(f"     Barcode: {product['barcode']}")
        print(f"     Categories: {product['categories']}")
        print()


def lookup_barcode():
    """Lookup a single product on OpenFoodFacts by barcode."""
    barcode = input("Enter barcode: ").strip()
    if not barcode:
        print("Barcode is required.")
        return
    data, status = _api("get", f"/inventory/lookup/barcode/{barcode}")
    if status == 404:
        print("Product not found on OpenFoodFacts.")
        return
    if status != 200:
        print(f"Error: {data}")
        return
    print("\nProduct found on OpenFoodFacts:")
    for key, val in data.items():
        print(f"  {key}: {val}")
    print()


def import_from_api():
    """Fetch a product from OpenFoodFacts by barcode and add it to inventory."""
    barcode = input("Enter barcode to import: ").strip()
    if not barcode:
        print("Barcode is required.")
        return
    try:
        price = float(input("Set price: "))
        stock = int(input("Set stock count: "))
    except ValueError:
        print("Invalid price or stock value.")
        return
    data, status = _api(
        "post",
        f"/inventory/import/{barcode}",
        json={"price": price, "stock": stock},
    )
    if status == 201:
        print(f"Imported '{data['product_name']}' (ID: {data['id']}).")
    elif status == 404:
        print("Product not found on OpenFoodFacts.")
    else:
        print(f"Error: {data}")


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def _print_item(item):
    print(f"\n  ID:          {item['id']}")
    print(f"  Name:        {item['product_name']}")
    print(f"  Brand:       {item['brands']}")
    print(f"  Barcode:     {item['barcode']}")
    print(f"  Categories:  {item['categories']}")
    print(f"  Quantity:    {item['quantity']}")
    print(f"  Price:       ${item['price']:.2f}")
    print(f"  Stock:       {item['stock']}")
    print()


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

MENU = """
========================================
  Inventory Management System — CLI
========================================
  1. View all inventory
  2. View single item
  3. Add new item
  4. Update item (price/stock)
  5. Delete item
  6. Search OpenFoodFacts by name
  7. Lookup barcode on OpenFoodFacts
  8. Import product from OpenFoodFacts
  0. Exit
========================================
"""

ACTIONS = {
    "1": view_all,
    "2": view_one,
    "3": add_item,
    "4": update_item,
    "5": delete_item,
    "6": search_external,
    "7": lookup_barcode,
    "8": import_from_api,
}


def main():
    """Run the interactive CLI loop."""
    print(MENU)
    while True:
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            sys.exit(0)
        action = ACTIONS.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
