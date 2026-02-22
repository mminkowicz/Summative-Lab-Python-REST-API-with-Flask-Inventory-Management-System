"""
Mock inventory database modeled after OpenFoodFacts product data.
Each item has an ID plus fields that mirror what the OpenFoodFacts API returns.
"""

inventory = [
    {
        "id": 1,
        "barcode": "0041570054529",
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "categories": "Plant-based milk, Beverages",
        "ingredients_text": "Filtered water, almonds, cane sugar, calcium carbonate, sea salt, potassium citrate, sunflower lecithin, gellan gum, vitamin A palmitate, vitamin D2, DL-alpha-tocopherol acetate",
        "quantity": "64 fl oz",
        "price": 4.99,
        "stock": 120,
    },
    {
        "id": 2,
        "barcode": "0011110838834",
        "product_name": "Crunchy Peanut Butter",
        "brands": "Kroger",
        "categories": "Spreads, Nut butters",
        "ingredients_text": "Roasted peanuts, sugar, palm oil, salt",
        "quantity": "16 oz",
        "price": 3.49,
        "stock": 85,
    },
    {
        "id": 3,
        "barcode": "0021130126026",
        "product_name": "Greek Yogurt Vanilla",
        "brands": "Chobani",
        "categories": "Dairy, Yogurts",
        "ingredients_text": "Nonfat yogurt, cane sugar, water, natural vanilla flavor, fruit pectin, lemon juice concentrate",
        "quantity": "5.3 oz",
        "price": 1.79,
        "stock": 200,
    },
    {
        "id": 4,
        "barcode": "0038000138416",
        "product_name": "Frosted Flakes Cereal",
        "brands": "Kellogg's",
        "categories": "Breakfast cereals, Cereals",
        "ingredients_text": "Milled corn, sugar, malt flavoring, high fructose corn syrup, salt, iron, vitamin C",
        "quantity": "13.5 oz",
        "price": 4.29,
        "stock": 60,
    },
    {
        "id": 5,
        "barcode": "0049000006346",
        "product_name": "Coca-Cola Classic",
        "brands": "Coca-Cola",
        "categories": "Beverages, Sodas",
        "ingredients_text": "Carbonated water, high fructose corn syrup, caramel color, phosphoric acid, natural flavors, caffeine",
        "quantity": "12 fl oz",
        "price": 1.99,
        "stock": 300,
    },
]

_next_id = 6


def get_next_id():
    """Return the next available ID and increment the counter."""
    global _next_id
    current = _next_id
    _next_id += 1
    return current
