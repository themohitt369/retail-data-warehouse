
import re
from datetime import datetime
from pathlib import Path

from sqlalchemy import text

from src.db_connection import engine


PROJECT_ROOT = Path(__file__).resolve().parent.parent

SQL_FILE = PROJECT_ROOT / "sql" / "analytics_queries.sql"

REPORT_DIR = PROJECT_ROOT / "reports" / "analytics"

REPORT_FILE = REPORT_DIR / "analytical_report.md"


def load_analytical_queries():
    """Read and separate named SQL queries from the SQL file."""

    sql_content = SQL_FILE.read_text(encoding="utf-8")

    sections = re.split(
        r"(?m)^-- QUERY:\s*([a-z0-9_]+)\s*$",
        sql_content
    )

    queries = {}

    for index in range(1, len(sections), 2):
        query_name = sections[index].strip()
        query_sql = sections[index + 1].strip()

        if query_sql:
            queries[query_name] = query_sql

    if not queries:
        raise ValueError("No analytical queries found in SQL file.")

    return queries


def execute_analytical_queries(queries):
    """Execute all analytical SQL queries against the warehouse."""

    results = {}

    with engine.connect() as connection:

        for query_name, query_sql in queries.items():

            result = connection.execute(
                text(query_sql)
            )

            columns = list(result.keys())
            rows = result.mappings().all()

            results[query_name] = {
                "columns": columns,
                "rows": rows,
            }

            print(
                f"{query_name}: {len(rows)} records returned"
            )

    return results


def generate_analytics_report(results):
    """Save analytical query results in a Markdown report."""

    report_lines = [
        "# Retail Data Warehouse — Analytical Report",
        "",
        (
            f"**Generated at:** "
            f"{datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}"
        ),
        "",
    ]

    for query_name, result in results.items():

        columns = result["columns"]
        rows = result["rows"]

        report_lines.extend([
            f"## {query_name.replace('_', ' ').title()}",
            "",
        ])

        if not rows:
            report_lines.extend([
                "No records returned.",
                "",
            ])
            continue

        # Create Markdown table header
        report_lines.append(
            "| " + " | ".join(columns) + " |"
        )

        report_lines.append(
            "| " + " | ".join(["---"] * len(columns)) + " |"
        )

        # Add query result rows
        for row in rows:

            values = [
                str(row[column]).replace("|", "\\|")
                if row[column] is not None
                else "NULL"
                for column in columns
            ]

            report_lines.append(
                "| " + " | ".join(values) + " |"
            )

        report_lines.append("")

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_FILE.write_text(
        "\n".join(report_lines),
        encoding="utf-8"
    )

    print(f"\nAnalytical report generated: {REPORT_FILE}")


def run_analytics():
    """Run all warehouse analytical queries."""

    print("\nRETAIL DATA WAREHOUSE")
    print("ANALYTICAL SQL REPORTING")
    print("=" * 50)

    try:
        print("\n[1/3] LOADING ANALYTICAL QUERIES")

        queries = load_analytical_queries()

        print(f"Queries loaded: {len(queries)}")

        print("\n[2/3] EXECUTING ANALYTICAL QUERIES")

        results = execute_analytical_queries(queries)

        print("\n[3/3] GENERATING ANALYTICAL REPORT")

        generate_analytics_report(results)

        print("\n" + "=" * 50)
        print("ANALYTICAL REPORTING SUCCESSFUL")

    except Exception as error:
        print("\nANALYTICAL REPORTING FAILED")
        print(f"Error: {error}")
        raise


if __name__ == "__main__":
    run_analytics()
