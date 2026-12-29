
from sqlalchemy import text

from src.db_connection import engine
from src.source_loader import extract_all_sources
from src.data_validator import validate_all
from src.data_transformer import transform_all
from src.scd_handler import sync_customer_scd2


# SQL statements for dimension loading
INSERT_CUSTOMER = text("""
    INSERT INTO dim_customer (
        customer_id,
        customer_name,
        email,
        city,
        state,
        effective_start_date,
        effective_end_date,
        is_current,
        gender,
        country
    )
    VALUES (
        :customer_id,
        :customer_name,
        :email,
        :city,
        :state,
        :effective_start_date,
        :effective_end_date,
        :is_current,
        :gender,
        :country
    )
    ON CONFLICT (customer_id) WHERE is_current = TRUE
    DO NOTHING
""")

INSERT_PRODUCT = text("""
    INSERT INTO dim_product (
        product_id,
        product_name,
        category,
        current_price,
        brand,
        cost_price
    )
    VALUES (
        :product_id,
        :product_name,
        :category,
        :current_price,
        :brand,
        :cost_price
    )
    ON CONFLICT (product_id)
    DO NOTHING
""")

INSERT_STORE = text("""
    INSERT INTO dim_store (
        store_id,
        store_name,
        region,
        city,
        state,
        country,
        store_type
    )
    VALUES (
        :store_id,
        :store_name,
        :region,
        :city,
        :state,
        :country,
        :store_type
    )
    ON CONFLICT (store_id)
    DO NOTHING
""")

INSERT_DATE = text("""
    INSERT INTO dim_date (
        date_key,
        full_date,
        day,
        month,
        quarter,
        year,
        weekday
    )
    VALUES (
        :date_key,
        :full_date,
        :day,
        :month,
        :quarter,
        :year,
        :weekday
    )
    ON CONFLICT DO NOTHING
""")


def load_dimension(connection, table_name, sql_statement, records):
    """Insert dimension records and return inserted row count."""

    if not records:
        return 0

    result = connection.execute(sql_statement, records)

    inserted_count = result.rowcount

    print(
        f"{table_name}: "
        f"{inserted_count} records inserted"
    )

    return inserted_count


def load_all_dimensions(transformed_data):
    """Load all four dimension tables in one transaction."""

    inserted_counts = {}

    with engine.begin() as connection:

        customer_stats = sync_customer_scd2(
    connection,
    transformed_data["customers"]
)

        inserted_counts["dim_customer"] = customer_stats["inserted"]

        inserted_counts["dim_product"] = load_dimension(
            connection,
            "dim_product",
            INSERT_PRODUCT,
            transformed_data["products"]
        )

        inserted_counts["dim_store"] = load_dimension(
            connection,
            "dim_store",
            INSERT_STORE,
            transformed_data["stores"]
        )

        inserted_counts["dim_date"] = load_dimension(
            connection,
            "dim_date",
            INSERT_DATE,
            transformed_data["dates"]
        )

    return inserted_counts


def main():
    """Extract, validate, transform and load dimensions."""

    print("RETAIL DATA WAREHOUSE")
    print("DIMENSION TABLE LOADING")
    print("=" * 45)

    try:
        # Step 1: Extract source data
        raw_data = extract_all_sources()

        # Step 2: Validate source data
        errors = validate_all(raw_data)

        if errors:
            print("\nVALIDATION FAILED. LOADING STOPPED.")

            for error in errors:
                print(f"- {error}")

            return

        # Step 3: Transform source data
        transformed_data = transform_all(raw_data)

        # Step 4: Load dimensions
        print("\nLoading dimension tables...")

        inserted_counts = load_all_dimensions(
            transformed_data
        )

        print("=" * 45)
        print("DIMENSION LOADING SUCCESSFUL")

        for table_name, count in inserted_counts.items():
            print(f"{table_name}: {count} inserted")

        print("\nAll dimension tables processed.")

    except Exception as error:
        print("\nDIMENSION LOADING FAILED")
        print(f"Error: {error}")
        print("Database transaction has been rolled back if loading failed.")
        raise


if __name__ == "__main__":
    main()
