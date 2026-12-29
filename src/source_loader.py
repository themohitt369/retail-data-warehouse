
import csv
from pathlib import Path


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw source data directory
RAW_DATA_DIR = BASE_DIR / "data" / "raw"


# Expected columns in each source CSV
EXPECTED_COLUMNS = {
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


def extract_csv(dataset_name):
    """
    Extract records from a source CSV file.

    Returns:
        list[dict]: Extracted CSV records.
    """

    if dataset_name not in EXPECTED_COLUMNS:
        raise ValueError(
            f"Unknown dataset: {dataset_name}"
        )

    file_path = RAW_DATA_DIR / f"{dataset_name}.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Source file not found: {file_path}"
        )

    records = []

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(
                f"CSV file is empty: {dataset_name}.csv"
            )

        headers = reader.fieldnames

        if len(headers) != len(set(headers)):
            raise ValueError(
                f"Duplicate column names in {dataset_name}.csv"
            )

        missing_columns = [
            column
            for column in EXPECTED_COLUMNS[dataset_name]
            if column not in headers
        ]

        if missing_columns:
            raise ValueError(
                f"Missing columns in {dataset_name}.csv: "
                f"{missing_columns}"
            )

        for row_number, row in enumerate(reader, start=2):

            # Detect rows with extra CSV fields
            if None in row:
                raise ValueError(
                    f"Unexpected extra fields in "
                    f"{dataset_name}.csv at row {row_number}"
                )

            records.append(row)

    if not records:
        raise ValueError(
            f"No data records found in {dataset_name}.csv"
        )

    return records


def extract_all_sources():
    """
    Extract all four source datasets.

    Returns:
        dict: Dataset names mapped to their records.
    """

    extracted_data = {}

    for dataset_name in EXPECTED_COLUMNS:

        records = extract_csv(dataset_name)

        extracted_data[dataset_name] = records

        print(
            f"Extracted {dataset_name}.csv: "
            f"{len(records)} records"
        )

    return extracted_data


def main():
    """Run source extraction and display summary."""

    print("RETAIL DATA WAREHOUSE")
    print("SOURCE DATA EXTRACTION")
    print("=" * 40)

    extracted_data = extract_all_sources()

    total_records = sum(
        len(records)
        for records in extracted_data.values()
    )

    print("=" * 40)
    print("EXTRACTION SUCCESSFUL")
    print(f"Total datasets: {len(extracted_data)}")
    print(f"Total records: {total_records}")


if __name__ == "__main__":
    main()
