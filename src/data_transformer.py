
from datetime import date
from decimal import Decimal

from src.source_loader import extract_all_sources
from src.data_validator import validate_all


def to_decimal(value):
    """Convert a numeric string into Decimal."""
    return Decimal(str(value).strip())


def transform_customers(records):
    """Transform raw customer records for dim_customer."""

    transformed = []

    for record in records:
        customer = {
            "customer_id": record["customer_id"].strip(),
            "customer_name": (
                record["first_name"].strip()
                + " "
                + record["last_name"].strip()
            ),
            "email": record["email"].strip(),
            "gender": record["gender"].strip(),
            "city": record["city"].strip(),
            "state": record["state"].strip(),
            "country": record["country"].strip(),
            "effective_start_date": date.fromisoformat(
                record["signup_date"].strip()
            ),
            "effective_end_date": None,
            "is_current": True,
        }

        transformed.append(customer)

    return transformed


def transform_products(records):
    """Transform raw product records for dim_product."""

    transformed = []

    for record in records:
        product = {
            "product_id": record["product_id"].strip(),
            "product_name": record["product_name"].strip(),
            "category": record["category"].strip(),
            "brand": record["brand"].strip(),
            "current_price": to_decimal(record["unit_price"]),
            "cost_price": to_decimal(record["cost_price"]),
        }

        transformed.append(product)

    return transformed


def transform_stores(records):
    """Transform raw store records for dim_store."""

    transformed = []

    for record in records:
        store = {
            "store_id": record["store_id"].strip(),
            "store_name": record["store_name"].strip(),
            "region": None,
            "city": record["city"].strip(),
            "state": record["state"].strip(),
            "country": record["country"].strip(),
            "store_type": record["store_type"].strip(),
        }

        transformed.append(store)

    return transformed


def transform_dates(sales_records):
    """Generate unique date dimension records from sales."""

    unique_dates = set()

    for record in sales_records:
        sale_date = date.fromisoformat(
            record["sale_date"].strip()
        )
        unique_dates.add(sale_date)

    transformed = []

    for full_date in sorted(unique_dates):
        date_record = {
            "date_key": int(full_date.strftime("%Y%m%d")),
            "full_date": full_date,
            "day": full_date.day,
            "month": full_date.month,
            "quarter": (full_date.month - 1) // 3 + 1,
            "year": full_date.year,
            "weekday": full_date.strftime("%A"),
        }

        transformed.append(date_record)

    return transformed


def transform_sales(records):
    """Transform raw sales records for fact_sales."""

    transformed = []

    for record in records:
        quantity = int(record["quantity"])
        unit_price = to_decimal(record["unit_price"])
        discount_amount = to_decimal(record["discount_amount"])

        gross_amount = Decimal(quantity) * unit_price
        net_amount = gross_amount - discount_amount

        sale_date = date.fromisoformat(
            record["sale_date"].strip()
        )

        sale = {
            "order_id": record["sale_id"].strip(),
            "date_key": int(sale_date.strftime("%Y%m%d")),
            "customer_id": record["customer_id"].strip(),
            "product_id": record["product_id"].strip(),
            "store_id": record["store_id"].strip(),
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_amount": discount_amount,
            "payment_method": record["payment_method"].strip(),
            "total_amount": gross_amount,
            "net_amount": net_amount,
        }

        transformed.append(sale)

    return transformed


def transform_all(data):
    """Transform all validated source datasets."""

    return {
        "customers": transform_customers(data["customers"]),
        "products": transform_products(data["products"]),
        "stores": transform_stores(data["stores"]),
        "dates": transform_dates(data["sales"]),
        "sales": transform_sales(data["sales"]),
    }


def main():
    """Extract, validate and transform source data."""

    print("RETAIL DATA WAREHOUSE")
    print("DATA TRANSFORMATION")
    print("=" * 40)

    try:
        raw_data = extract_all_sources()

        errors = validate_all(raw_data)

        if errors:
            print("VALIDATION FAILED. TRANSFORMATION STOPPED.")

            for error in errors:
                print(f"- {error}")

            return

        transformed_data = transform_all(raw_data)

    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"TRANSFORMATION FAILED: {error}")
        return

    print("=" * 40)
    print("TRANSFORMATION SUCCESSFUL")

    for dataset_name, records in transformed_data.items():
        print(f"{dataset_name}: {len(records)} records")

    print("=" * 40)
    print("All transformed datasets are ready for warehouse loading.")


if __name__ == "__main__":
    main()
