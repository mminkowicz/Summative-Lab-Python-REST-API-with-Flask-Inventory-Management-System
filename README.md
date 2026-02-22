# Inventory Management System — Python REST API with Flask

A Flask-based REST API that manages product inventory with full CRUD operations, integration with the [OpenFoodFacts API](https://world.openfoodfacts.org/), and a CLI interface for employees.

## Features

- **CRUD API** — Create, Read, Update (PATCH), and Delete inventory items via RESTful endpoints
- **External API Integration** — Look up products on OpenFoodFacts by barcode or name and import them into inventory
- **CLI Tool** — Interactive command-line menu to manage inventory without needing a browser
- **Test Suite** — 38 unit tests covering API endpoints, CLI commands, and external API interactions (using `pytest` and `unittest.mock`)

## Project Structure

```
├── app.py               # Flask REST API (all endpoints)
├── inventory_data.py    # Mock inventory database (in-memory array)
├── external_api.py      # OpenFoodFacts API integration
├── cli.py               # Interactive CLI tool
├── requirements.txt     # Python dependencies
├── tests/
│   ├── test_app.py          # API endpoint tests
│   ├── test_external_api.py # External API tests (mocked)
│   └── test_cli.py          # CLI command tests (mocked)
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.10+
- pip

### Steps

```bash
# Clone the repository
git clone <repo-url>
cd "Summative Lab- Python REST API with Flask- Inventory Management System"

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

## Running the Application

### Start the Flask API Server

```bash
python app.py
```

The server starts at `http://127.0.0.1:5000` with debug mode enabled.

### Launch the CLI

Open a **second terminal**, activate the virtual environment, and run:

```bash
python cli.py
```

You will see an interactive menu:

```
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
```

## API Endpoints

| Method   | Endpoint                          | Description                                  |
|----------|-----------------------------------|----------------------------------------------|
| `GET`    | `/inventory`                      | Fetch all inventory items                    |
| `GET`    | `/inventory/<id>`                 | Fetch a single item by ID                    |
| `POST`   | `/inventory`                      | Add a new item (JSON body)                   |
| `PATCH`  | `/inventory/<id>`                 | Update fields on an existing item            |
| `DELETE` | `/inventory/<id>`                 | Remove an item                               |
| `GET`    | `/inventory/lookup/barcode/<code>`| Lookup a product on OpenFoodFacts by barcode |
| `GET`    | `/inventory/lookup/search?name=`  | Search OpenFoodFacts by product name         |
| `POST`   | `/inventory/import/<barcode>`     | Import a product from OpenFoodFacts          |

### Example Requests

**Create an item:**

```bash
curl -X POST http://127.0.0.1:5000/inventory \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Trail Mix", "brands": "Kirkland", "price": 12.99, "stock": 40}'
```

**Update price:**

```bash
curl -X PATCH http://127.0.0.1:5000/inventory/1 \
  -H "Content-Type: application/json" \
  -d '{"price": 5.49}'
```

**Import from OpenFoodFacts:**

```bash
curl -X POST http://127.0.0.1:5000/inventory/import/0041570054529 \
  -H "Content-Type: application/json" \
  -d '{"price": 4.99, "stock": 100}'
```

## Running Tests

```bash
python -m pytest tests/ -v
```

All tests use `unittest.mock` to simulate external API calls, so no network connection is required for testing.

## Technologies

- **Python 3** — Core language
- **Flask** — Web framework for REST API
- **Requests** — HTTP client for OpenFoodFacts API
- **pytest** — Testing framework
- **unittest.mock** — Mock library for isolating tests
