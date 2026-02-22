"""
Unit tests for Flask API endpoints.
Uses the Flask test client so no live server is needed.
"""

import pytest
from app import app
from inventory_data import inventory


@pytest.fixture
def client():
    """Create a Flask test client with a clean inventory for each test."""
    app.config["TESTING"] = True
    original = inventory.copy()
    yield app.test_client()
    inventory.clear()
    inventory.extend(original)


# ---- GET /inventory -------------------------------------------------------

class TestGetAllItems:
    def test_returns_list(self, client):
        resp = client.get("/inventory")
        assert resp.status_code == 200
        assert isinstance(resp.get_json(), list)

    def test_returns_all_items(self, client):
        resp = client.get("/inventory")
        data = resp.get_json()
        assert len(data) == len(inventory)


# ---- GET /inventory/<id> --------------------------------------------------

class TestGetSingleItem:
    def test_existing_item(self, client):
        resp = client.get("/inventory/1")
        assert resp.status_code == 200
        assert resp.get_json()["id"] == 1

    def test_nonexistent_item(self, client):
        resp = client.get("/inventory/9999")
        assert resp.status_code == 404
        assert "error" in resp.get_json()


# ---- POST /inventory ------------------------------------------------------

class TestCreateItem:
    def test_create_valid_item(self, client):
        payload = {
            "product_name": "Test Chips",
            "brands": "TestBrand",
            "price": 2.50,
            "stock": 10,
        }
        resp = client.post("/inventory", json=payload)
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["product_name"] == "Test Chips"
        assert "id" in data

    def test_create_without_name(self, client):
        resp = client.post("/inventory", json={"price": 1.0})
        assert resp.status_code == 400

    def test_create_empty_body(self, client):
        resp = client.post("/inventory", content_type="application/json")
        assert resp.status_code == 400


# ---- PATCH /inventory/<id> ------------------------------------------------

class TestUpdateItem:
    def test_update_price(self, client):
        resp = client.patch("/inventory/1", json={"price": 9.99})
        assert resp.status_code == 200
        assert resp.get_json()["price"] == 9.99

    def test_update_stock(self, client):
        resp = client.patch("/inventory/1", json={"stock": 500})
        assert resp.status_code == 200
        assert resp.get_json()["stock"] == 500

    def test_update_nonexistent(self, client):
        resp = client.patch("/inventory/9999", json={"price": 1.0})
        assert resp.status_code == 404

    def test_update_no_data(self, client):
        resp = client.patch("/inventory/1", content_type="application/json")
        assert resp.status_code == 400


# ---- DELETE /inventory/<id> -----------------------------------------------

class TestDeleteItem:
    def test_delete_existing(self, client):
        resp = client.delete("/inventory/1")
        assert resp.status_code == 200
        assert "deleted" in resp.get_json()["message"].lower()

    def test_delete_nonexistent(self, client):
        resp = client.delete("/inventory/9999")
        assert resp.status_code == 404

    def test_delete_removes_from_list(self, client):
        count_before = len(client.get("/inventory").get_json())
        client.delete("/inventory/1")
        count_after = len(client.get("/inventory").get_json())
        assert count_after == count_before - 1
