
from datetime import date
from decimal import Decimal, InvalidOperation
import sys

from src.source_loader import extract_all_sources


# Required fields for each dataset
REQUIRED_FIELDS = {
    "customers": [
        "customer_id",
        "first_name",
        "last_name",
        "email",
        "gender",
        "city",
        "state",
        "country",
        "signup_date",
    ],
    "products": [
        "product_id",
        "product_name",
        "category",
        "brand",
        "unit_price",
        "cost_price",
    ],
    "stores": [
        "store_id",
        "store_name",
        "city",
        "state",
        "country",
        "store_type",
    ],
    "sales": [
        "sale_id",
        "customer_id",
        "product_id",
        "store_id",
        "sale_date",
        "quantity",
        "unit_price",
        "discount_amount",
        "payment_method",
    ],
}


def add_error(errors, message):
    """Add a validation error to the error list."""
    errors.append(message)


def check_required_fields(dataset_name, records, errors):
    """Check that required fields are present and non-empty."""

    for row_number, record in enumerate(records, start=2):

        for field in REQUIRED_FIELDS[dataset_name]:

            value = record.get(field)

            if value is None or not str(value).strip():
                add_error(
                    errors,
                    f"{dataset_name}.csv row {row_number}: "
                    f"{field} is missing"
                )


def check_unique_ids(dataset_name, records, id_field, errors):
    """Check duplicate identifiers."""

    seen_ids = set()

    for row_number, record in enumerate(records, start=2):

        identifier = record.get(id_field, "").strip()

        if not identifier:
            continue

        if identifier in seen_ids:
            add_error(
                errors,
                f"{dataset_name}.csv row {row_number}: "
                f"duplicate {id_field} = {identifier}"
            )
        else:
            seen_ids.add(identifier)


def check_date(value, dataset_name, field, row_number, errors):
    """Check ISO date format and calendar validity."""

    try:
        date.fromisoformat(value.strip())
    except (ValueError, AttributeError):
        add_error(
            errors,
            f"{dataset_name}.csv row {row_number}: "
            f"invalid {field} = {value}"
        )


def check_decimal(value, dataset_name, field, row_number, errors):
    """Convert a value to Decimal for accurate numeric validation."""

    try:
        number = Decimal(str(value).strip())

        if not number.is_finite():
            raise InvalidOperation

        return number

    except (InvalidOperation, ValueError, AttributeError):
        add_error(
            errors,
            f"{dataset_name}.csv row {row_number}: "
            f"invalid numeric value for {field} = {value}"
        )
        return None


def validate_customers(records, errors):
    """Validate customer records."""

    for row_number, record in enumerate(records, start=2):

        signup_date = record.get("signup_date", "").strip()

        if signup_date:
            check_date(
                signup_date,
                "customers",
                "signup_date",
                row_number,
                errors
            )


def validate_products(records, errors):
    """Validate product prices."""

    for row_number, record in enumerate(records, start=2):

        unit_price = record.get("unit_price", "").strip()
        cost_price = record.get("cost_price", "").strip()

        if unit_price:
            value = check_decimal(
                unit_price, "products", "unit_price",
                row_number, errors
            )

            if value is not None and value < 0:
                add_error(
                    errors,
                    f"products.csv row {row_number}: "
                    "unit_price cannot be negative"
                )

        if cost_price:
            value = check_decimal(
                cost_price, "products", "cost_price",
                row_number, errors
            )

            if value is not None and value < 0:
                add_error(
                    errors,
                    f"products.csv row {row_number}: "
                    "cost_price cannot be negative"
                )


def validate_sales(records, customers, products, stores, errors):
    """Validate sales dates, numeric values and foreign keys."""

    customer_ids = {
        record["customer_id"].strip()
        for record in customers
        if record.get("customer_id", "").strip()
    }

    product_ids = {
        record["product_id"].strip()
        for record in products
        if record.get("product_id", "").strip()
    }

    store_ids = {
        record["store_id"].strip()
        for record in stores
        if record.get("store_id", "").strip()
    }

    for row_number, record in enumerate(records, start=2):

        customer_id = record.get("customer_id", "").strip()
        product_id = record.get("product_id", "").strip()
        store_id = record.get("store_id", "").strip()

        # Foreign-key checks
        if customer_id and customer_id not in customer_ids:
            add_error(
                errors,
                f"sales.csv row {row_number}: "
                f"unknown customer_id = {customer_id}"
            )

        if product_id and product_id not in product_ids:
            add_error(
                errors,
                f"sales.csv row {row_number}: "
                f"unknown product_id = {product_id}"
            )

        if store_id and store_id not in store_ids:
            add_error(
                errors,
                f"sales.csv row {row_number}: "
                f"unknown store_id = {store_id}"
            )

        # Date validation
        sale_date = record.get("sale_date", "").strip()

        if sale_date:
            check_date(
                sale_date,
                "sales",
                "sale_date",
                row_number,
                errors
            )

        # Numeric validation
        quantity = record.get("quantity", "").strip()
        unit_price = record.get("unit_price", "").strip()
        discount = record.get("discount_amount", "").strip()

        quantity_value = None
        price_value = None
        discount_value = None

        if quantity:
            quantity_value = check_decimal(
                quantity, "sales", "quantity",
                row_number, errors
            )

            if (
                quantity_value is not None
                and (
                    quantity_value <= 0
                    or quantity_value != quantity_value.to_integral_value()
                )
            ):
                add_error(
                    errors,
                    f"sales.csv row {row_number}: "
                    "quantity must be a positive whole number"
                )

        if unit_price:
            price_value = check_decimal(
                unit_price, "sales", "unit_price",
                row_number, errors
            )

            if price_value is not None and price_value < 0:
                add_error(
                    errors,
                    f"sales.csv row {row_number}: "
                    "unit_price cannot be negative"
                )

        if discount:
            discount_value = check_decimal(
                discount, "sales", "discount_amount",
                row_number, errors
            )

            if discount_value is not None and discount_value < 0:
                add_error(
                    errors,
                    f"sales.csv row {row_number}: "
                    "discount_amount cannot be negative"
                )

        # Discount cannot exceed gross transaction amount
        if (
            quantity_value is not None
            and price_value is not None
            and discount_value is not None
            and quantity_value > 0
            and price_value >= 0
            and discount_value >= 0
        ):
            gross_amount = quantity_value * price_value

            if discount_value > gross_amount:
                add_error(
                    errors,
                    f"sales.csv row {row_number}: "
                    "discount exceeds gross sale amount"
                )


def validate_all(data):
    """Run all source data validation checks."""

    errors = []

    # Normalize missing CSV values for safe validation
    for records in data.values():
        for record in records:
            for field, value in record.items():
                if value is None:
                    record[field] = ""

    for dataset_name, records in data.items():

        check_required_fields(
            dataset_name, records, errors
        )

    check_unique_ids(
        "customers", data["customers"],
        "customer_id", errors
    )

    check_unique_ids(
        "products", data["products"],
        "product_id", errors
    )

    check_unique_ids(
        "stores", data["stores"],
        "store_id", errors
    )

    check_unique_ids(
        "sales", data["sales"],
        "sale_id", errors
    )

    validate_customers(data["customers"], errors)
    validate_products(data["products"], errors)

    validate_sales(
        data["sales"],
        data["customers"],
        data["products"],
        data["stores"],
        errors
    )

    return errors


def main():
    """Extract and validate all source datasets."""

    print("RETAIL DATA WAREHOUSE")
    print("DATA VALIDATION")
    print("=" * 40)

    try:
        data = extract_all_sources()
        errors = validate_all(data)

    except (FileNotFoundError, ValueError) as error:
        print(f"\nVALIDATION COULD NOT RUN: {error}")
        sys.exit(1)

    print("=" * 40)

    if errors:
        print("VALIDATION FAILED")
        print(f"Total issues found: {len(errors)}")

        for error in errors:
            print(f"- {error}")

        sys.exit(1)

    total_records = sum(
        len(records) for records in data.values()
    )

    print("VALIDATION SUCCESSFUL")
    print(f"Datasets checked: {len(data)}")
    print(f"Records checked: {total_records}")
    print("Validation issues: 0")


if __name__ == "__main__":
    main()
