
from datetime import date, timedelta

from sqlalchemy import text


# Customer attributes tracked for historical changes
TRACKED_COLUMNS = [
    "customer_name",
    "email",
    "gender",
    "city",
    "state",
    "country",
]


# Find the current version of a customer
SELECT_CURRENT_CUSTOMER = text("""
    SELECT
        customer_key,
        customer_id,
        customer_name,
        email,
        gender,
        city,
        state,
        country,
        effective_start_date
    FROM dim_customer
    WHERE customer_id = :customer_id
      AND is_current = TRUE
    FOR UPDATE
""")


# Close the old customer version
CLOSE_CUSTOMER_VERSION = text("""
    UPDATE dim_customer
    SET
        effective_end_date = :effective_end_date,
        is_current = FALSE
    WHERE customer_key = :customer_key
""")


# Insert a new customer version
INSERT_CUSTOMER_VERSION = text("""
    INSERT INTO dim_customer (
        customer_id,
        customer_name,
        email,
        gender,
        city,
        state,
        country,
        effective_start_date,
        effective_end_date,
        is_current
    )
    VALUES (
        :customer_id,
        :customer_name,
        :email,
        :gender,
        :city,
        :state,
        :country,
        :effective_start_date,
        NULL,
        TRUE
    )
""")


def has_customer_changed(existing, incoming):
    """Compare tracked attributes between two customer versions."""

    return any(
        existing[column] != incoming[column]
        for column in TRACKED_COLUMNS
    )


def process_customer_scd2(connection, customer, change_date):
    """
    Insert a new customer or create a new historical version
    when tracked customer attributes have changed.
    """

    result = connection.execute(
        SELECT_CURRENT_CUSTOMER,
        {"customer_id": customer["customer_id"]}
    )

    existing = result.mappings().first()

    # Customer does not exist: insert initial version
    if existing is None:
        connection.execute(
            INSERT_CUSTOMER_VERSION,
            customer
        )
        return "inserted"

    # No tracked attribute has changed
    if not has_customer_changed(existing, customer):
        return "unchanged"

    old_start_date = existing["effective_start_date"]

    if change_date <= old_start_date:
        raise ValueError(
            f"Change date must be after the existing start date "
            f"for customer {customer['customer_id']}"
        )

    # Close the previous version
    connection.execute(
        CLOSE_CUSTOMER_VERSION,
        {
            "customer_key": existing["customer_key"],
            "effective_end_date": change_date - timedelta(days=1),
        }
    )

    # Create the new version
    new_version = dict(customer)
    new_version["effective_start_date"] = change_date
    new_version["effective_end_date"] = None
    new_version["is_current"] = True

    connection.execute(
        INSERT_CUSTOMER_VERSION,
        new_version
    )

    return "updated"


def sync_customer_scd2(connection, customers, change_date=None):
    """Synchronize customer records using SCD Type 2."""

    if change_date is None:
        change_date = date.today()

    if not isinstance(change_date, date):
        raise TypeError("change_date must be a date object")

    stats = {
        "inserted": 0,
        "updated": 0,
        "unchanged": 0,
    }

    for customer in customers:
        status = process_customer_scd2(
            connection,
            customer,
            change_date
        )

        stats[status] += 1

    print(
        "Customer SCD Type 2: "
        f"{stats['inserted']} inserted, "
        f"{stats['updated']} updated, "
        f"{stats['unchanged']} unchanged"
    )

    return stats
