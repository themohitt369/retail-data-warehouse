from datetime import datetime
from pathlib import Path

from sqlalchemy import text

from src.db_connection import engine


PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORT_DIR = PROJECT_ROOT / "reports" / "data_quality"

REPORT_FILE = REPORT_DIR / "warehouse_quality_report.md"


# Count records in each warehouse table
TABLE_COUNTS_QUERY = text("""
    SELECT
        (SELECT COUNT(*) FROM dim_customer) AS customers,
        (SELECT COUNT(*) FROM dim_product) AS products,
        (SELECT COUNT(*) FROM dim_store) AS stores,
        (SELECT COUNT(*) FROM dim_date) AS dates,
        (SELECT COUNT(*) FROM fact_sales) AS sales
""")


# Find duplicate transaction IDs
DUPLICATE_FACT_QUERY = text("""
    SELECT COUNT(*)
    FROM (
        SELECT order_id
        FROM fact_sales
        GROUP BY order_id
        HAVING COUNT(*) > 1
    ) AS duplicates
""")


# Check missing dimension references
REFERENTIAL_INTEGRITY_QUERY = text("""
    SELECT
        COUNT(*) FILTER (
            WHERE d.date_key IS NULL
        ) AS missing_dates,

        COUNT(*) FILTER (
            WHERE c.customer_key IS NULL
        ) AS missing_customers,

        COUNT(*) FILTER (
            WHERE p.product_key IS NULL
        ) AS missing_products,

        COUNT(*) FILTER (
            WHERE s.store_key IS NULL
        ) AS missing_stores

    FROM fact_sales f

    LEFT JOIN dim_date d
        ON f.date_key = d.date_key

    LEFT JOIN dim_customer c
        ON f.customer_key = c.customer_key

    LEFT JOIN dim_product p
        ON f.product_key = p.product_key

    LEFT JOIN dim_store s
        ON f.store_key = s.store_key
""")


def get_warehouse_metrics():
    """Fetch actual warehouse record counts and quality metrics."""

    with engine.connect() as connection:

        counts = connection.execute(
            TABLE_COUNTS_QUERY
        ).mappings().one()

        duplicate_count = connection.execute(
            DUPLICATE_FACT_QUERY
        ).scalar_one()

        integrity = connection.execute(
            REFERENTIAL_INTEGRITY_QUERY
        ).mappings().one()

    return {
        "table_counts": dict(counts),
        "duplicate_facts": duplicate_count,
        "integrity": dict(integrity),
    }


def generate_data_quality_report(raw_data, validation_errors=None):
    """Generate a Markdown report for source and warehouse quality."""

    if validation_errors is None:
        validation_errors = []

    # Source record counts
    source_counts = {
        name: len(records)
        for name, records in raw_data.items()
    }

    total_source_records = sum(source_counts.values())

    # Fetch actual warehouse metrics
    metrics = get_warehouse_metrics()

    table_counts = metrics["table_counts"]
    integrity = metrics["integrity"]

    # Determine overall quality status
    integrity_issues = sum(integrity.values())

    if validation_errors or integrity_issues or metrics["duplicate_facts"]:
        quality_status = "ISSUES FOUND"
    else:
        quality_status = "PASSED"

    # Build report content
    report_lines = [
        "# Retail Data Warehouse — Data Quality Report",
        "",
        f"**Generated at:** {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        "",
        f"**Overall Status:** {quality_status}",
        "",
        "## 1. Source Data Summary",
        "",
        "| Dataset | Records |",
        "|---|---:|",
    ]

    for name, count in source_counts.items():
        report_lines.append(f"| {name} | {count} |")

    report_lines.extend([
        f"| **Total** | **{total_source_records}** |",
        "",
        "## 2. Source Validation",
        "",
        f"**Validation errors:** {len(validation_errors)}",
        "",
    ])

    if validation_errors:
        for error in validation_errors:
            report_lines.append(f"- {error}")
    else:
        report_lines.append("No source validation errors found.")

    report_lines.extend([
        "",
        "## 3. Warehouse Table Summary",
        "",
        "| Table | Records |",
        "|---|---:|",
    ])

    for table_name, count in table_counts.items():
        report_lines.append(f"| {table_name} | {count} |")

    report_lines.extend([
        "",
        "## 4. Duplicate Fact Records",
        "",
        f"**Duplicate order IDs:** {metrics['duplicate_facts']}",
        "",
        "## 5. Referential Integrity",
        "",
        "| Check | Missing References |",
        "|---|---:|",
        f"| Date dimension | {integrity['missing_dates']} |",
        f"| Customer dimension | {integrity['missing_customers']} |",
        f"| Product dimension | {integrity['missing_products']} |",
        f"| Store dimension | {integrity['missing_stores']} |",
        "",
        "## 6. Final Assessment",
        "",
        f"**Status: {quality_status}**",
        "",
    ])

    if quality_status == "PASSED":
        report_lines.append(
            "No source validation, duplicate fact, or referential "
            "integrity issues were detected by these checks."
        )
    else:
        report_lines.append(
            "Review the validation errors and warehouse quality "
            "checks listed above before treating the data as clean."
        )

    # Create directory if it does not exist
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Write report to disk
    REPORT_FILE.write_text(
        "\n".join(report_lines),
        encoding="utf-8"
    )

    print(f"\nData quality report generated: {REPORT_FILE}")

    return quality_status