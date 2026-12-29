
import pytest

from src import source_loader


CUSTOMER_HEADERS = [
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "gender",
    "city",
    "state",
    "country",
    "signup_date",
]


def create_csv(directory, filename, content):
    """Create a temporary CSV file for testing."""

    file_path = directory / filename
    file_path.write_text(content, encoding="utf-8")

    return file_path


@pytest.fixture
def raw_data_dir(tmp_path, monkeypatch):
    """Redirect source loader to a temporary directory."""

    monkeypatch.setattr(
        source_loader,
        "RAW_DATA_DIR",
        tmp_path
    )

    return tmp_path


def test_extract_valid_csv(raw_data_dir):
    """Valid CSV should return a list of dictionaries."""

    content = (
        ",".join(CUSTOMER_HEADERS)
        + "\n"
        + "C001,Mohit,Pal,mohit@example.com,Male,Delhi,Delhi,India,2025-01-01\n"
    )

    create_csv(
        raw_data_dir,
        "customers.csv",
        content
    )

    records = source_loader.extract_csv("customers")

    assert len(records) == 1
    assert records[0]["customer_id"] == "C001"
    assert records[0]["first_name"] == "Mohit"


def test_unknown_dataset_raises_error():
    """Unknown dataset names should raise ValueError."""

    with pytest.raises(ValueError, match="Unknown dataset"):
        source_loader.extract_csv("employees")


def test_missing_csv_raises_error(raw_data_dir):
    """Missing source files should raise FileNotFoundError."""

    with pytest.raises(FileNotFoundError):
        source_loader.extract_csv("customers")


def test_empty_csv_raises_error(raw_data_dir):
    """An empty CSV file should raise ValueError."""

    create_csv(
        raw_data_dir,
        "customers.csv",
        ""
    )

    with pytest.raises(ValueError, match="CSV file is empty"):
        source_loader.extract_csv("customers")


def test_duplicate_headers_raise_error(raw_data_dir):
    """Duplicate CSV column names should be rejected."""

    content = (
        "customer_id,customer_id,"
        + ",".join(CUSTOMER_HEADERS[1:])
        + "\n"
    )

    create_csv(
        raw_data_dir,
        "customers.csv",
        content
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        source_loader.extract_csv("customers")


def test_missing_columns_raise_error(raw_data_dir):
    """CSV files must contain all expected columns."""

    content = "customer_id,first_name\nC001,Mohit\n"

    create_csv(
        raw_data_dir,
        "customers.csv",
        content
    )

    with pytest.raises(ValueError, match="Missing columns"):
        source_loader.extract_csv("customers")


def test_extra_csv_fields_raise_error(raw_data_dir):
    """Rows containing unexpected extra fields should be rejected."""

    content = (
        ",".join(CUSTOMER_HEADERS)
        + "\n"
        + "C001,Mohit,Pal,mohit@example.com,Male,"
          "Delhi,Delhi,India,2025-01-01,EXTRA\n"
    )

    create_csv(
        raw_data_dir,
        "customers.csv",
        content
    )

    with pytest.raises(ValueError, match="Unexpected extra fields"):
        source_loader.extract_csv("customers")


def test_csv_without_records_raises_error(raw_data_dir):
    """A CSV containing headers but no data should be rejected."""

    content = ",".join(CUSTOMER_HEADERS) + "\n"

    create_csv(
        raw_data_dir,
        "customers.csv",
        content
    )

    with pytest.raises(ValueError, match="No data records"):
        source_loader.extract_csv("customers")
