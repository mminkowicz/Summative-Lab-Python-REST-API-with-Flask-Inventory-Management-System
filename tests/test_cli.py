"""
Unit tests for CLI commands.
Uses unittest.mock to simulate API responses and user input.
"""

from unittest.mock import patch, MagicMock
import cli


SAMPLE_ITEMS = [
    {
        "id": 1,
        "barcode": "111",
        "product_name": "Test Product",
        "brands": "TestBrand",
        "categories": "Snacks",
        "ingredients_text": "Salt, flour",
        "quantity": "10 oz",
        "price": 3.99,
        "stock": 50,
    }
]


class TestViewAll:
    @patch("cli._api")
    def test_displays_items(self, mock_api, capsys):
        mock_api.return_value = (SAMPLE_ITEMS, 200)
        cli.view_all()
        output = capsys.readouterr().out
        assert "Test Product" in output

    @patch("cli._api")
    def test_empty_inventory(self, mock_api, capsys):
        mock_api.return_value = ([], 200)
        cli.view_all()
        output = capsys.readouterr().out
        assert "empty" in output.lower()

    @patch("cli._api")
    def test_connection_error(self, mock_api, capsys):
        mock_api.return_value = ({"error": "Cannot connect"}, 0)
        cli.view_all()
        output = capsys.readouterr().out
        assert "error" in output.lower()


class TestViewOne:
    @patch("builtins.input", return_value="1")
    @patch("cli._api")
    def test_existing_item(self, mock_api, mock_input, capsys):
        mock_api.return_value = (SAMPLE_ITEMS[0], 200)
        cli.view_one()
        output = capsys.readouterr().out
        assert "Test Product" in output

    @patch("builtins.input", return_value="999")
    @patch("cli._api")
    def test_not_found(self, mock_api, mock_input, capsys):
        mock_api.return_value = ({"error": "Item not found"}, 404)
        cli.view_one()
        output = capsys.readouterr().out
        assert "not found" in output.lower()

    @patch("builtins.input", return_value="abc")
    def test_invalid_id(self, mock_input, capsys):
        cli.view_one()
        output = capsys.readouterr().out
        assert "invalid" in output.lower()


class TestAddItem:
    @patch("builtins.input", side_effect=["Chips", "Lays", "123", "Snacks", "8 oz", "2.99", "100"])
    @patch("cli._api")
    def test_successful_add(self, mock_api, mock_input, capsys):
        mock_api.return_value = ({"id": 10, "product_name": "Chips"}, 201)
        cli.add_item()
        output = capsys.readouterr().out
        assert "added" in output.lower()

    @patch("builtins.input", side_effect=["", ])
    def test_empty_name(self, mock_input, capsys):
        cli.add_item()
        output = capsys.readouterr().out
        assert "required" in output.lower()

    @patch("builtins.input", side_effect=["Chips", "Lays", "123", "Snacks", "8 oz", "bad", "100"])
    def test_invalid_price(self, mock_input, capsys):
        cli.add_item()
        output = capsys.readouterr().out
        assert "invalid" in output.lower()


class TestUpdateItem:
    @patch("builtins.input", side_effect=["1", "5.99", ""])
    @patch("cli._api")
    def test_update_price(self, mock_api, mock_input, capsys):
        mock_api.return_value = ({**SAMPLE_ITEMS[0], "price": 5.99}, 200)
        cli.update_item()
        output = capsys.readouterr().out
        assert "updated" in output.lower()

    @patch("builtins.input", side_effect=["abc"])
    def test_invalid_id(self, mock_input, capsys):
        cli.update_item()
        output = capsys.readouterr().out
        assert "invalid" in output.lower()

    @patch("builtins.input", side_effect=["1", "", ""])
    def test_nothing_to_update(self, mock_input, capsys):
        cli.update_item()
        output = capsys.readouterr().out
        assert "nothing" in output.lower()


class TestDeleteItem:
    @patch("builtins.input", side_effect=["1", "y"])
    @patch("cli._api")
    def test_successful_delete(self, mock_api, mock_input, capsys):
        mock_api.return_value = ({"message": "Item 1 deleted"}, 200)
        cli.delete_item()
        output = capsys.readouterr().out
        assert "deleted" in output.lower()

    @patch("builtins.input", side_effect=["1", "n"])
    def test_cancelled(self, mock_input, capsys):
        cli.delete_item()
        output = capsys.readouterr().out
        assert "cancelled" in output.lower()


class TestSearchExternal:
    @patch("builtins.input", return_value="milk")
    @patch("cli._api")
    def test_results_found(self, mock_api, mock_input, capsys):
        mock_api.return_value = (
            [{"product_name": "Oat Milk", "brands": "Oatly", "barcode": "111", "categories": "Bev"}],
            200,
        )
        cli.search_external()
        output = capsys.readouterr().out
        assert "Oat Milk" in output

    @patch("builtins.input", return_value="zzz")
    @patch("cli._api")
    def test_no_results(self, mock_api, mock_input, capsys):
        mock_api.return_value = ([], 200)
        cli.search_external()
        output = capsys.readouterr().out
        assert "no results" in output.lower()


class TestImportFromApi:
    @patch("builtins.input", side_effect=["0041570054529", "4.99", "50"])
    @patch("cli._api")
    def test_successful_import(self, mock_api, mock_input, capsys):
        mock_api.return_value = (
            {"id": 10, "product_name": "Almond Milk"},
            201,
        )
        cli.import_from_api()
        output = capsys.readouterr().out
        assert "imported" in output.lower()

    @patch("builtins.input", side_effect=["0000000000000", "1.0", "1"])
    @patch("cli._api")
    def test_not_found(self, mock_api, mock_input, capsys):
        mock_api.return_value = ({"error": "Product not found"}, 404)
        cli.import_from_api()
        output = capsys.readouterr().out
        assert "not found" in output.lower()
