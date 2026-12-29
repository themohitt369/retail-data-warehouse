
import csv
from pathlib import Path

from sqlalchemy import text

from src.config import PROJECT_ROOT
from src.db_connection import engine


def check_folders():
    folders = [
        "data/raw",
        "data/processed",
        "logs",
        "reports/analytics",
        "reports/data_quality",
        "screenshots",
        "sql",
        "src",
        "tests",
    ]

    print("\nFOLDER VERIFICATION")

    for folder in folders:
        path = PROJECT_ROOT / folder
        status = "PASS" if path.is_dir() else "FAIL"
        print(f"[{status}] {folder}")


def check_files():
    files = [
        ".env",
        ".env.example",
        ".gitignore",
        "requirements.txt",
        "sql/create_schema.sql",
        "sql/create_tables.sql",
        "sql/analytics_queries.sql",
        "src/config.py",
        "src/db_connection.py",
        "src/main.py",
        "src/source_loader.py",
        "src/data_validator.py",
        "src/dimension_manager.py",
        "src/scd_handler.py",
        "src/fact_manager.py",
        "src/warehouse_loader.py",
        "src/analytics.py",
        "src/data_quality_report.py",
    ]

    print("\nFILE VERIFICATION")

    for filename in files:
        path = PROJECT_ROOT / filename
        status = "PASS" if path.is_file() else "FAIL"
        print(f"[{status}] {filename}")


def check_csv_files():
    filenames = [
        "customers.csv",
        "products.csv",
        "stores.csv",
        "sales.csv",
    ]

    print("\nSOURCE CSV VERIFICATION")

    for filename in filenames:
        path = PROJECT_ROOT / "data" / "raw" / filename

        if not path.is_file():
            print(f"[FAIL] {filename}: File missing")
            continue

        try:
            with path.open(
                "r", encoding="utf-8-sig", newline=""
            ) as file:
                reader = csv.reader(file)
                headers = next(reader, None)
                row_count = sum(1 for _ in reader)

            if not headers or row_count == 0:
                print(f"[FAIL] {filename}: Empty or missing headers")
            else:
                print(
                    f"[PASS] {filename}: "
                    f"{row_count} data rows, "
                    f"{len(headers)} columns"
                )

        except (OSError, UnicodeError, csv.Error) as error:
            print(f"[FAIL] {filename}: {error}")


def check_database():
    print("\nDATABASE VERIFICATION")

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("""
                    SELECT
                        current_database(),
                        current_user,
                        version()
                """)
            )

            database, user, version = result.fetchone()

            table_count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM information_schema.tables
                    WHERE table_type = 'BASE TABLE'
                    AND table_schema NOT IN (
                        'pg_catalog',
                        'information_schema'
                    )
                """)
            ).scalar_one()

        print("[PASS] PostgreSQL connection")
        print(f"Database: {database}")
        print(f"User: {user}")
        print(f"User tables: {table_count}")
        print(f"Version: {version}")

        if database != "retail_warehouse":
            print("[FAIL] Unexpected database name")
        else:
            print("[PASS] Correct database name")

        if table_count == 0:
            print("[FAIL] No user tables found")
        else:
            print("[PASS] User tables found")

    except Exception as error:
        print(f"[FAIL] Database verification: {error}")


if __name__ == "__main__":
    print("RETAIL DATA WAREHOUSE - SETUP VERIFICATION")
    print("=" * 48)

    check_folders()
    check_files()
    check_csv_files()
    check_database()

    engine.dispose()

    print("\nVERIFICATION FINISHED")
