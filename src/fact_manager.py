
from datetime import datetime

from sqlalchemy import text

from src.db_connection import engine
from src.source_loader import extract_all_sources
from src.data_validator import validate_all
from src.data_transformer import transform_all


# Find the date dimension key
GET_DATE_KEY = text("""
    SELECT date_key
    FROM dim_date
    WHERE date_key = :date_key
""")


# Find the correct historical customer version
GET_CUSTOMER_KEY = text("""
    SELECT customer_key
    FROM dim_customer
    WHERE customer_id = :customer_id
      AND effective_start_date <= :sale_date
      AND (
          effective_end_date IS NULL
          OR effective_end_date >= :sale_date
      )
""")


# Find product surrogate key
GET_PRODUCT_KEY = text("""
    SELECT product_key
    FROM dim_product
    WHERE product_id = :product_id
""")


# Find store surrogate key
GET_STORE_KEY = text("""
    SELECT store_key
    FROM dim_store
    WHERE store_id = :store_id
""")


# Insert sales fact record
INSERT_FACT_SALE = text("""
    INSERT INTO fact_sales (
        order_id,
        date_key,
        customer_key,
        product_key,
        store_key,
        quantity,
        unit_price,
        discount_amount,
        payment_method
    )
    VALUES (
        :order_id,
        :date_key,
        :customer_key,
        :product_key,
        :store_key,
        :quantity,
        :unit_price,
        :discount_amount,
        :payment_method
    )
    ON CONFLICT (order_id)
    DO NOTHING
""")


def get_sale_date(date_key):
    """Convert YYYYMMDD integer into a Python date."""

    return datetime.strptime(
        str(date_key),
        "%Y%m%d"
    ).date()


def resolve_dimension_keys(connection, sale):
    """Resolve business IDs into warehouse surrogate keys."""

    sale_date = get_sale_date(sale["date_key"])

    date_key = connection.execute(
        GET_DATE_KEY,
        {"date_key": sale["date_key"]}
    ).scalar_one_or_none()

    customer_key = connection.execute(
        GET_CUSTOMER_KEY,
        {
            "customer_id": sale["customer_id"],
            "sale_date": sale_date,
        }
    ).scalar_one_or_none()

    product_key = connection.execute(
        GET_PRODUCT_KEY,
        {"product_id": sale["product_id"]}
    ).scalar_one_or_none()

    store_key = connection.execute(
        GET_STORE_KEY,
        {"store_id": sale["store_id"]}
    ).scalar_one_or_none()

    resolved_keys = {
        "date_key": date_key,
        "customer_key": customer_key,
        "product_key": product_key,
        "store_key": store_key,
    }

    missing_keys = [
        key
        for key, value in resolved_keys.items()
        if value is None
    ]

    if missing_keys:
        raise ValueError(
            f"Dimension lookup failed for sale "
            f"{sale['order_id']}: {missing_keys}"
        )

    return resolved_keys


def load_fact_sales(connection, sales_records):
    """Load sales records into fact_sales."""

    inserted_count = 0
    skipped_count = 0

    for sale in sales_records:

        # Resolve dimension surrogate keys
        dimension_keys = resolve_dimension_keys(
            connection,
            sale
        )

        # Prepare final fact record
        fact_record = {
            "order_id": sale["order_id"],
            "date_key": dimension_keys["date_key"],
            "customer_key": dimension_keys["customer_key"],
            "product_key": dimension_keys["product_key"],
            "store_key": dimension_keys["store_key"],
            "quantity": sale["quantity"],
            "unit_price": sale["unit_price"],
            "discount_amount": sale["discount_amount"],
            "payment_method": sale["payment_method"],
        }

        # Insert transaction
        result = connection.execute(
            INSERT_FACT_SALE,
            fact_record
        )

        if result.rowcount == 1:
            inserted_count += 1
        else:
            skipped_count += 1

    return inserted_count, skipped_count


def main():
    """Extract, validate, transform and load fact records."""

    print("RETAIL DATA WAREHOUSE")
    print("FACT TABLE LOADING")
    print("=" * 45)

    try:
        # Step 1: Extract
        raw_data = extract_all_sources()

        # Step 2: Validate
        errors = validate_all(raw_data)

        if errors:
            print("\nVALIDATION FAILED. FACT LOADING STOPPED.")

            for error in errors:
                print(f"- {error}")

            return

        # Step 3: Transform
        transformed_data = transform_all(raw_data)

        # Step 4: Load fact table
        print("\nLoading fact_sales...")

        with engine.begin() as connection:

            inserted, skipped = load_fact_sales(
                connection,
                transformed_data["sales"]
            )

        print("=" * 45)
        print("FACT LOADING SUCCESSFUL")
        print(f"Records inserted: {inserted}")
        print(f"Duplicate records skipped: {skipped}")
        print(f"Records processed: {inserted + skipped}")

    except Exception as error:
        print("\nFACT LOADING FAILED")
        print(f"Error: {error}")
        print("Database transaction rolled back if loading failed.")
        raise


if __name__ == "__main__":
    main()
