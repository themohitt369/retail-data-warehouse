
from unittest.mock import patch

import pytest

from src import main


def test_pipeline_stops_when_validation_fails():
    raw_data = {
        "customers": [{"customer_id": "C001"}],
        "products": [],
        "stores": [],
        "sales": [],
    }

    validation_errors = [
        "customers.csv row 2: email is missing"
    ]

    with (
        patch.object(main, "extract_all_sources", return_value=raw_data),
        patch.object(main, "validate_all", return_value=validation_errors),
        patch.object(main, "generate_data_quality_report") as report,
        patch.object(main, "transform_all") as transform,
        patch.object(main, "load_all_dimensions") as dimensions,
        patch.object(main, "load_fact_sales") as facts,
    ):
        result = main.run_pipeline()

    assert result is False
    report.assert_called_once_with(raw_data, validation_errors)
    transform.assert_not_called()
    dimensions.assert_not_called()
    facts.assert_not_called()


def test_pipeline_propagates_unexpected_exception():
    with patch.object(
        main,
        "extract_all_sources",
        side_effect=RuntimeError("Source extraction failed"),
    ):
        with pytest.raises(
            RuntimeError,
            match="Source extraction failed"
        ):
            main.run_pipeline()
