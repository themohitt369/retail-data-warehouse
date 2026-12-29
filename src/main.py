from src.db_connection import engine
from src.source_loader import extract_all_sources
from src.data_validator import validate_all
from src.data_transformer import transform_all
from src.dimension_manager import load_all_dimensions
from src.fact_manager import load_fact_sales
from src.data_quality_report import generate_data_quality_report


def run_pipeline():
    """Execute the complete Retail Data Warehouse ETL pipeline."""

    print("\nRETAIL DATA WAREHOUSE")
    print("ETL PIPELINE ORCHESTRATION")
    print("=" * 50)

    try:
        # Step 1: Extract source data
        print("\n[1/6] EXTRACTING SOURCE DATA")

        raw_data = extract_all_sources()

        total_records = sum(
            len(records)
            for records in raw_data.values()
        )

        print(f"Total source records extracted: {total_records}")

        # Step 2: Validate source data
        print("\n[2/6] VALIDATING SOURCE DATA")

        errors = validate_all(raw_data)

        if errors:
            print("VALIDATION FAILED. PIPELINE STOPPED.")

            for error in errors:
                print(f"- {error}")

            generate_data_quality_report(
                raw_data,
                errors
            )

            return False

        print("Data validation successful.")
        
        # Step 3: Transform source data
        print("\n[3/6] TRANSFORMING SOURCE DATA")

        transformed_data = transform_all(raw_data)

        print("Data transformation successful.")

        # Step 4: Load dimension tables
        print("\n[4/6] LOADING DIMENSION TABLES")

        dimension_counts = load_all_dimensions(
            transformed_data
        )

        print("Dimension loading completed.")

        # Step 5: Load fact table
        print("\n[5/6] LOADING FACT TABLE")

        with engine.begin() as connection:

            inserted, skipped = load_fact_sales(
                connection,
                transformed_data["sales"]
            )

        print("Fact loading completed.")

        # Step 6: Generate data quality report
        print("\n[6/6] GENERATING DATA QUALITY REPORT")

        quality_status = generate_data_quality_report(
            raw_data,
            errors
        )

        print(f"Data quality status: {quality_status}")
        # Step 7: Pipeline summary
        print("\n[7/7] ETL PIPELINE SUMMARY")
        print("=" * 50)

        print(f"Source records extracted: {total_records}")

        print("\nDimension records inserted:")

        for table_name, count in dimension_counts.items():
            print(f"{table_name}: {count}")

        print("\nFact table results:")
        print(f"Records inserted: {inserted}")
        print(f"Duplicate records skipped: {skipped}")
        print(f"Records processed: {inserted + skipped}")

        print("\n" + "=" * 50)
        print("ETL PIPELINE EXECUTION SUCCESSFUL")
        
        return True
    
    except Exception as error:
        print("\nETL PIPELINE FAILED")
        print(f"Error: {error}")
        print("Check the error before rerunning the pipeline.")
        raise


if __name__ == "__main__":
    run_pipeline()