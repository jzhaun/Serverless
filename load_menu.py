import boto3
from decimal import Decimal
table = boto3.resource(
    "dynamodb"
).Table("CafeMenu")
items = [
    {
        "itemId": "LATTE",
        "name": "Latte",
        "description":
            "Espresso with steamed milk",
        "price": Decimal("4.99"),
        "category": "Coffee",
        "available": True
    },
    {
        "itemId": "CAPPUCCINO",
        "name": "Cappuccino",
        "description":
            "Espresso with foam",
        "price": Decimal("5.49"),
        "category": "Coffee",
        "available": True
    },
    {
        "itemId": "MOCHA",
        "name": "Mocha",
        "description":
            "Chocolate coffee drink",
        "price": Decimal("5.99"),
        "category": "Coffee",
        "available": True
    },
    {
        "itemId": "CROISSANT",
        "name": "Croissant",
        "description":
            "Buttery pastry",
        "price": Decimal("3.99"),
        "category": "Pastry",
        "available": True
    },
    {
        "itemId": "COOKIE",
        "name": "Chocolate Chip Cookie",
        "description":
            "Fresh baked cookie",
        "price": Decimal("2.50"),
        "category": "Pastry",
        "available": True
    },
    {
        "itemId": "STRAWBERRY_TART",
        "name": "Strawberry Tart",
        "description":
            "Fresh strawberry tart",
        "price": Decimal("6.99"),
        "category": "Dessert",
        "available": True
    },
    {
        "itemId": "HOT_CHOCOLATE",
        "name": "Hot Chocolate",
        "description":
            "Rich chocolate drink",
        "price": Decimal("4.50"),
        "category": "Drink",
        "available": True
    }
]
for item in items:
    table.put_item(Item=item)
print("Menu loaded")
