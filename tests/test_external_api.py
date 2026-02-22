"""
Unit tests for external API integration (OpenFoodFacts).
Uses unittest.mock to avoid real network calls.
"""

from unittest.mock import patch, MagicMock
from external_api import fetch_product_by_barcode, search_products_by_name


MOCK_BARCODE_RESPONSE = {
    "status": 1,
    "product": {
        "code": "0041570054529",
        "product_name": "Almond Milk",
        "brands": "Silk",
        "categories": "Plant-based milk",
        "ingredients_text": "Filtered water, almonds",
        "quantity": "64 fl oz",
    },
}

MOCK_SEARCH_RESPONSE = {
    "products": [
        {
            "code": "111",
            "product_name": "Oat Milk",
            "brands": "Oatly",
            "categories": "Beverages",
            "ingredients_text": "Water, oats",
            "quantity": "32 oz",
        },
        {
            "code": "222",
            "product_name": "Soy Milk",
            "brands": "Silk",
            "categories": "Beverages",
            "ingredients_text": "Water, soybeans",
            "quantity": "64 oz",
        },
    ]
}


class TestFetchByBarcode:
    @patch("external_api.requests.get")
    def test_successful_lookup(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = MOCK_BARCODE_RESPONSE
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        result = fetch_product_by_barcode("0041570054529")
        assert result is not None
        assert result["product_name"] == "Almond Milk"
        assert result["brands"] == "Silk"

    @patch("external_api.requests.get")
    def test_product_not_found(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"status": 0}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        result = fetch_product_by_barcode("0000000000000")
        assert result is None

    @patch("external_api.requests.get")
    def test_network_error(self, mock_get):
        import requests
        mock_get.side_effect = requests.ConnectionError("No network")
        result = fetch_product_by_barcode("0041570054529")
        assert result is None


class TestSearchByName:
    @patch("external_api.requests.get")
    def test_successful_search(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = MOCK_SEARCH_RESPONSE
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = search_products_by_name("milk")
        assert len(results) == 2
        assert results[0]["product_name"] == "Oat Milk"

    @patch("external_api.requests.get")
    def test_no_results(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"products": []}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = search_products_by_name("zzzzzzzzz")
        assert results == []

    @patch("external_api.requests.get")
    def test_network_error(self, mock_get):
        import requests
        mock_get.side_effect = requests.ConnectionError("No network")
        results = search_products_by_name("milk")
        assert results == []
