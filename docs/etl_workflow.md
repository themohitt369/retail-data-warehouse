# ETL Workflow

## 1. Overview

The Retail Data Warehouse project uses an ETL workflow to move retail data from CSV source files into a PostgreSQL data warehouse.

ETL stands for:

- **Extract:** Read data from source files.
- **Transform:** Prepare source records in the required structure.
- **Load:** Store validated data in warehouse dimension and fact tables.

After the warehouse loading process, analytical SQL queries are used to generate business summaries.

## 2. Source Files

The pipeline uses four retail source files:

| Source File | Purpose |
|---|---|
| `customers.csv` | Customer information |
| `products.csv` | Product information |
| `stores.csv` | Store information |
| `sales.csv` | Retail sales transactions |

The project source dataset contains 55 records across these files:

- 10 customer records
- 10 product records
- 5 store records
- 30 sales records

## 3. ETL Workflow Diagram

```mermaid
flowchart TD
    A["Start Pipeline"] --> B["Extract: Load CSV Files"]
    B --> C["Transform: Prepare Source Data"]
    C --> D["Validate: Apply Data Quality Checks"]
    D --> E["Load Dimension Tables"]
    E --> F["Apply Customer SCD Type 2 Logic"]
    F --> G["Load Sales Fact Table"]
    G --> H["Run Analytical Queries"]
    H --> I["Generate / Review Reports"]
    I --> J["End"]

    D --> K["Validation Issues"]
    K --> L["Handle According to Pipeline Rules"]
```

The diagram describes the logical workflow. The exact implementation and execution order are controlled by the project code.

## 4. ETL Stages

### Stage 1: Extract Source Data

**Responsible module:** `src/source_loader.py`

The extraction stage reads the retail CSV files and makes their records available to the pipeline.

Input files:

- `customers.csv`
- `products.csv`
- `stores.csv`
- `sales.csv`

**Output:** Source records available for further processing.

### Stage 2: Transform Source Data

**Responsible module:** `src/data_transformer.py`

The transformation stage prepares the extracted records for warehouse processing.

Typical responsibilities include:

- Preparing values in the required format.
- Applying the project's transformation rules.
- Producing structured records for validation.

**Output:** Transformed source records.

### Stage 3: Validate Data

**Responsible module:** `src/data_validator.py`

The validation stage checks whether records satisfy the project's data quality rules.

Its purpose is to identify invalid or inconsistent data before warehouse loading.

Data quality checks help reduce the risk of inserting unsuitable records into warehouse tables.

**Output:** Validation results and records handled according to the pipeline's validation rules.

### Stage 4: Load Dimension Tables

**Responsible module:** `src/dimension_manager.py`

Dimension tables store descriptive information used for analysis.

The warehouse dimensions are:

- `dim_customer`
- `dim_product`
- `dim_store`
- `dim_date`

Dimension records are loaded or managed before the related sales fact records are inserted.

### Stage 5: Apply SCD Type 2

**Responsible module:** `src/scd_handler.py`

The project applies Slowly Changing Dimension Type 2 logic to customer dimension history.

When a tracked customer attribute changes, the previous version is retained and a new version is created.

This allows historical sales analysis to preserve the customer dimension version relevant to the transaction.

### Stage 6: Load the Fact Table

**Responsible module:** `src/fact_manager.py`

The fact-loading stage stores sales transaction records in `fact_sales`.

The fact table connects sales transactions to the relevant dimension records through their keys.

This creates the central transaction table used for analytical queries.

### Stage 7: Analytics and Reporting

**Responsible resource:** `sql/analytics_queries.sql`

After warehouse loading, analytical queries retrieve business information from the warehouse.

The project includes an analytical report at:

`reports/analytics/analytical_report.md`

Data quality reports are maintained under:

`reports/data_quality/`

## 5. Workflow Execution

The application is started from the project root:

```powershell
python main.py
```

The command-line interface provides the available operations:

| Option | Operation |
|---|---|
| `1` | Run ETL |
| `2` | Run Analytics |
| `3` | Run All (ETL + Analytics) |
| `0` | Exit |

Selecting **Run All** executes the combined ETL and analytics workflow through the application interface.

## 6. Data Warehouse Output

The completed project demonstration produced the following sales summary:

| Metric | Result |
|---|---:|
| Total Transactions | 30 |
| Total Quantity Sold | 46 |
| Gross Sales | 391,600.00 |
| Total Discounts | 15,450.00 |
| Net Sales | 376,150.00 |

The net sales calculation is:

`Net Sales = Gross Sales - Total Discounts`

`376,150.00 = 391,600.00 - 15,450.00`

These values represent the demonstrated project output, not guaranteed results for every future dataset.

## 7. Error Handling and Data Quality

The project includes validation and error-handling logic supported by automated tests.

The testing suite covers important pipeline components, including:

- Source loading
- Data transformation
- Data validation
- SCD Type 2 handling
- Fact management
- Pipeline error handling

The completed automated test suite reported **37 passing tests**.

**Transaction-scope note:** Dimension and fact loading use separate transaction scopes. The entire ETL workflow should not be described as one atomic database transaction. A failure in a later stage does not imply that earlier committed stages are automatically rolled back.

## 8. Related Files

| File | Responsibility |
|---|---|
| `main.py` | Application entry point |
| `src/cli.py` | Command-line interface |
| `src/source_loader.py` | Source data loading |
| `src/data_transformer.py` | Data transformation |
| `src/data_validator.py` | Data validation |
| `src/dimension_manager.py` | Dimension management |
| `src/scd_handler.py` | SCD Type 2 handling |
| `src/fact_manager.py` | Fact-table management |
| `src/db_connection.py` | Database connectivity |
| `sql/01_create_star_schema.sql` | Star schema creation |
| `sql/analytics_queries.sql` | Analytical SQL queries |
| `sql/verification_queries.sql` | Database verification queries |

## 9. Related Documentation

- [System Architecture](architecture.md)
- [Database Schema](database_schema.md)

