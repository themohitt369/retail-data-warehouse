
from datetime import date
from unittest.mock import MagicMock

import pytest

from src.scd_handler import (
    has_customer_changed,
    process_customer_scd2,
    sync_customer_scd2,
)


def customer_record():
    return {
        "customer_id": "C001",
        "customer_name": "Mohit Pal",
        "email": "mohit@example.com",
        "gender": "Male",
        "city": "Delhi",
        "state": "Delhi",
        "country": "India",
        "effective_start_date": date(2025, 1, 1),
        "effective_end_date": None,
        "is_current": True,
    }


def existing_customer():
    return {
        "customer_key": 1,
        "customer_id": "C001",
        "customer_name": "Mohit Pal",
        "email": "mohit@example.com",
        "gender": "Male",
        "city": "Delhi",
        "state": "Delhi",
        "country": "India",
        "effective_start_date": date(2025, 1, 1),
    }


def mock_connection(existing=None):
    connection = MagicMock()
    result = MagicMock()
    mappings = MagicMock()

    mappings.first.return_value = existing
    result.mappings.return_value = mappings
    connection.execute.return_value = result

    return connection


def test_has_customer_changed_returns_false():
    existing = existing_customer()
    incoming = customer_record()

    assert has_customer_changed(existing, incoming) is False


def test_has_customer_changed_returns_true():
    existing = existing_customer()
    incoming = customer_record()
    incoming["city"] = "Mumbai"

    assert has_customer_changed(existing, incoming) is True


def test_process_customer_scd2_inserts_new_customer():
    connection = mock_connection(existing=None)
    customer = customer_record()

    result = process_customer_scd2(
        connection,
        customer,
        date(2025, 2, 1),
    )

    assert result == "inserted"
    assert connection.execute.call_count == 2

    insert_params = connection.execute.call_args_list[1].args[1]

    assert insert_params["customer_id"] == "C001"
    assert insert_params["is_current"] is True


def test_process_customer_scd2_unchanged_customer():
    existing = existing_customer()
    connection = mock_connection(existing)
    customer = customer_record()

    result = process_customer_scd2(
        connection,
        customer,
        date(2025, 2, 1),
    )

    assert result == "unchanged"
    assert connection.execute.call_count == 1


def test_process_customer_scd2_creates_new_version():
    existing = existing_customer()
    connection = mock_connection(existing)

    customer = customer_record()
    customer["city"] = "Mumbai"

    change_date = date(2025, 2, 1)

    result = process_customer_scd2(
        connection,
        customer,
        change_date,
    )

    assert result == "updated"
    assert connection.execute.call_count == 3

    close_params = connection.execute.call_args_list[1].args[1]

    assert close_params["customer_key"] == 1
    assert close_params["effective_end_date"] == date(2025, 1, 31)

    insert_params = connection.execute.call_args_list[2].args[1]

    assert insert_params["customer_id"] == "C001"
    assert insert_params["city"] == "Mumbai"
    assert insert_params["effective_start_date"] == change_date
    assert insert_params["effective_end_date"] is None
    assert insert_params["is_current"] is True


def test_process_customer_scd2_rejects_invalid_change_date():
    existing = existing_customer()
    connection = mock_connection(existing)

    customer = customer_record()
    customer["city"] = "Mumbai"

    with pytest.raises(ValueError, match="Change date must be after"):
        process_customer_scd2(
            connection,
            customer,
            date(2025, 1, 1),
        )

    assert connection.execute.call_count == 1


def test_sync_customer_scd2_rejects_non_date_value():
    connection = mock_connection()

    with pytest.raises(TypeError, match="change_date must be a date object"):
        sync_customer_scd2(
            connection,
            [],
            change_date="2025-02-01",
        )
