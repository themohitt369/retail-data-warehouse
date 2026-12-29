
from src.data_validator import (
    check_required_fields,
    check_unique_ids,
    check_date,
    check_decimal,
    validate_all,
)


def valid_data():
    return {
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


def test_validate_all_valid_data():
    data = valid_data()

    errors = validate_all(data)

    assert errors == []


def test_check_required_fields_detects_missing_value():
    records = [
        {"customer_id": "C001", "first_name": ""}
    ]
    errors = []

    check_required_fields("customers", records, errors)

    assert any("first_name is missing" in error for error in errors)


def test_check_unique_ids_detects_duplicates():
    records = [
        {"customer_id": "C001"},
        {"customer_id": "C001"},
    ]
    errors = []

    check_unique_ids("customers", records, "customer_id", errors)

    assert len(errors) == 1
    assert "duplicate customer_id = C001" in errors[0]


def test_check_date_rejects_invalid_date():
    errors = []

    check_date("2025-02-30", "customers", "signup_date", 2, errors)

    assert len(errors) == 1
    assert "invalid signup_date" in errors[0]


def test_check_decimal_returns_decimal():
    errors = []

    result = check_decimal("125.50", "products", "unit_price", 2, errors)

    assert result is not None
    assert str(result) == "125.50"
    assert errors == []


def test_check_decimal_rejects_invalid_number():
    errors = []

    result = check_decimal("invalid", "products", "unit_price", 2, errors)

    assert result is None
    assert len(errors) == 1
    assert "invalid numeric value" in errors[0]


def test_validate_all_detects_duplicate_sale_ids():
    data = valid_data()
    data["sales"].append(data["sales"][0].copy())

    errors = validate_all(data)

    assert any("duplicate sale_id" in error for error in errors)


def test_validate_all_detects_unknown_foreign_keys():
    data = valid_data()
    data["sales"][0]["customer_id"] = "C999"

    errors = validate_all(data)

    assert any("unknown customer_id = C999" in error for error in errors)


def test_validate_all_detects_negative_product_price():
    data = valid_data()
    data["products"][0]["unit_price"] = "-100"

    errors = validate_all(data)

    assert any("unit_price cannot be negative" in error for error in errors)


def test_validate_all_detects_excessive_discount():
    data = valid_data()
    data["sales"][0]["quantity"] = "2"
    data["sales"][0]["unit_price"] = "100"
    data["sales"][0]["discount_amount"] = "250"

    errors = validate_all(data)

    assert any("discount exceeds gross sale amount" in error for error in errors)
