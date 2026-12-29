
from unittest.mock import MagicMock

import pytest

from src.fact_manager import (
    resolve_dimension_keys,
    load_fact_sales,
)


def sample_sale():
    return {
        "order_id": "T001",
        "date_key": 20250106,
        "customer_id": "C001",
        "product_id": "P001",
        "store_id": "S001",
        "quantity": 2,
        "unit_price": 500,
        "discount_amount": 50,
        "payment_method": "Card",
    }


def mock_lookup_connection(keys, insert_rowcount=1):
    connection = MagicMock()

    lookup_results = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=value))
        for value in keys
    ]

    insert_result = MagicMock(rowcount=insert_rowcount)

    connection.execute.side_effect = lookup_results + [insert_result]

    return connection


def test_fact_record_loads_successfully():
    connection = mock_lookup_connection(
        keys=[20250106, 1, 2, 3],
        insert_rowcount=1,
    )

    inserted, skipped = load_fact_sales(
        connection,
        [sample_sale()],
    )

    assert inserted == 1
    assert skipped == 0
    assert connection.execute.call_count == 5

    insert_params = connection.execute.call_args.args[1]

    assert insert_params["order_id"] == "T001"
    assert insert_params["date_key"] == 20250106
    assert insert_params["customer_key"] == 1
    assert insert_params["product_key"] == 2
    assert insert_params["store_key"] == 3


def test_fact_loading_fails_when_dimension_key_is_missing():
    connection = mock_lookup_connection(
        keys=[20250106, 1, None, 3],
    )

    with pytest.raises(ValueError, match="Dimension lookup failed"):
        resolve_dimension_keys(connection, sample_sale())

    # Missing key ke baad fact INSERT execute nahi hona chahiye.
    assert connection.execute.call_count == 4


def test_duplicate_fact_record_is_skipped():
    connection = mock_lookup_connection(
        keys=[20250106, 1, 2, 3],
        insert_rowcount=0,
    )

    inserted, skipped = load_fact_sales(
        connection,
        [sample_sale()],
    )

    assert inserted == 0
    assert skipped == 1
    assert connection.execute.call_count == 5
