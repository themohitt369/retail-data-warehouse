
from datetime import date
from decimal import Decimal

from src.data_transformer import (
    to_decimal,
    transform_customers,
    transform_products,
    transform_stores,
    transform_dates,
    transform_sales,
    transform_all,
)

def test_to_decimal():
    result = to_decimal("125.50")

    assert result == Decimal("125.50")
    assert isinstance(result, Decimal)

def test_transform_customers():
    records = [
        {
            "customer_id": " C001 ",
            "first_name": " Mohit ",
            "last_name": " Pal ",
            "email": "mohit@example.com",
            "gender": "Male",
            "city": "Delhi",
            "state": "Delhi",
            "country": "India",
            "signup_date": "2025-01-01",
        }
    ]

    result = transform_customers(records)

    assert len(result) == 1
    assert result[0]["customer_id"] == "C001"
    assert result[0]["customer_name"] == "Mohit Pal"
    assert result[0]["effective_start_date"] == date(2025, 1, 1)
    assert result[0]["effective_end_date"] is None
    assert result[0]["is_current"] is True

def test_transform_products():
    records = [
        {
            "product_id": "P001",
            "product_name": "Laptop",
            "category": "Electronics",
            "brand": "Brand A",
            "unit_price": "50000.00",
            "cost_price": "40000.00",
        }
    ]

    result = transform_products(records)

    assert len(result) == 1
    assert result[0]["product_id"] == "P001"
    assert result[0]["current_price"] == Decimal("50000.00")
    assert result[0]["cost_price"] == Decimal("40000.00")
    assert isinstance(result[0]["current_price"], Decimal)

def test_transform_stores():
    records = [
        {
            "store_id": "S001",
            "store_name": "Delhi Store",
            "city": "Delhi",
            "state": "Delhi",
            "country": "India",
            "store_type": "Retail",
        }
    ]

    result = transform_stores(records)

    assert len(result) == 1
    assert result[0]["store_id"] == "S001"
    assert result[0]["store_name"] == "Delhi Store"
    assert result[0]["region"] is None
    assert result[0]["store_type"] == "Retail"

def test_transform_dates():
    records = [
        {"sale_date": "2025-04-10"},
        {"sale_date": "2025-04-10"},
        {"sale_date": "2025-01-06"},
    ]

    result = transform_dates(records)

    assert len(result) == 2

    first_date = result[0]
    second_date = result[1]

    assert first_date["date_key"] == 20250106
    assert first_date["full_date"] == date(2025, 1, 6)
    assert first_date["quarter"] == 1
    assert first_date["weekday"] == "Monday"

    assert second_date["date_key"] == 20250410
    assert second_date["quarter"] == 2

def test_transform_sales():
    records = [
        {
            "sale_id": " T001 ",
            "customer_id": "C001",
            "product_id": "P001",
            "store_id": "S001",
            "sale_date": "2025-01-06",
            "quantity": "2",
            "unit_price": "500.00",
            "discount_amount": "50.00",
            "payment_method": "Card",
        }
    ]

    result = transform_sales(records)

    assert len(result) == 1
    assert result[0]["order_id"] == "T001"
    assert result[0]["date_key"] == 20250106
    assert result[0]["quantity"] == 2
    assert result[0]["unit_price"] == Decimal("500.00")
    assert result[0]["discount_amount"] == Decimal("50.00")
    assert result[0]["total_amount"] == Decimal("1000.00")
    assert result[0]["net_amount"] == Decimal("950.00")

def test_transform_all():
    data = {
        "customers": [
            {
                "customer_id": "C001",
                "first_name": "Mohit",
                "last_name": "Pal",
                "email": "mohit@example.com",
                "gender": "Male",
                "city": "Delhi",
                "state": "Delhi",
                "country": "India",
                "signup_date": "2025-01-01",
            }
        ],
        "products": [
            {
                "product_id": "P001",
                "product_name": "Laptop",
                "category": "Electronics",
                "brand": "Brand A",
                "unit_price": "50000",
                "cost_price": "40000",
            }
        ],
        "stores": [
            {
                "store_id": "S001",
                "store_name": "Delhi Store",
                "city": "Delhi",
                "state": "Delhi",
                "country": "India",
                "store_type": "Retail",
            }
        ],
        "sales": [
            {
                "sale_id": "T001",
                "customer_id": "C001",
                "product_id": "P001",
                "store_id": "S001",
                "sale_date": "2025-01-06",
                "quantity": "2",
                "unit_price": "500",
                "discount_amount": "50",
                "payment_method": "Card",
            }
        ],
    }

    result = transform_all(data)

    assert set(result.keys()) == {
        "customers",
        "products",
        "stores",
        "dates",
        "sales",
    }

    assert len(result["customers"]) == 1
    assert len(result["products"]) == 1
    assert len(result["stores"]) == 1
    assert len(result["dates"]) == 1
    assert len(result["sales"]) == 1