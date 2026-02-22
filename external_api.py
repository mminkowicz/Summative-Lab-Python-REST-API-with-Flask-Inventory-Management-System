"""
Integration with the OpenFoodFacts API.
Supports lookup by barcode and search by product name.
"""

import requests

BASE_URL = "https://world.openfoodfacts.org"


def fetch_product_by_barcode(barcode: str) -> dict | None:
    """
    Fetch a product from OpenFoodFacts by its barcode.
    Returns a dict with product details or None on failure.
    """
    url = f"{BASE_URL}/api/v2/product/{barcode}.json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get("status") == 1:
            return _extract_product(data["product"])
        return None
    except requests.RequestException:
        return None


def search_products_by_name(name: str, page_size: int = 5) -> list[dict]:
    """
    Search OpenFoodFacts for products matching a name query.
    Returns a list of product dicts (up to page_size results).
    """
    url = f"{BASE_URL}/cgi/search.pl"
    params = {
        "search_terms": name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": page_size,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        products = data.get("products", [])
        return [_extract_product(p) for p in products]
    except requests.RequestException:
        return []


def _extract_product(raw: dict) -> dict:
    """Pull the fields we care about from a raw OpenFoodFacts product."""
    return {
        "barcode": raw.get("code", ""),
        "product_name": raw.get("product_name", "Unknown"),
        "brands": raw.get("brands", "Unknown"),
        "categories": raw.get("categories", ""),
        "ingredients_text": raw.get("ingredients_text", ""),
        "quantity": raw.get("quantity", ""),
    }
