# System Architecture

## 1. Overview

The Retail Data Warehouse project is a Python-based data engineering application that processes retail source data and loads it into a PostgreSQL data warehouse.

The system follows a modular architecture. Each module is responsible for a specific part of the workflow, including source data loading, transformation, validation, dimension management, fact loading, database connectivity, and analytics.

The warehouse uses a star schema to organize retail data for analytical queries and reporting.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A["Retail Source CSV Files"] --> B["Source Loader"]
    B --> C["Data Transformer"]
    C --> D["Data Validator"]
    D --> E["Dimension Management"]
    E --> F["Fact Management"]
    F --> G[("PostgreSQL Data Warehouse")]
    G --> H["Analytics Queries"]
    H --> I["Analytical Reports"]

    J["Configuration"] --> B
    J --> G
    K["CLI / Main Application"] --> B
    K --> H
```

The diagram represents the logical processing flow. Configuration and the command-line interface support the application rather than acting as data transformation stages.

## 3. Main Architecture Components

### 3.1 Source Data Layer

The source data layer contains the retail CSV files used by the pipeline:

- `customers.csv`
- `products.csv`
- `stores.csv`
- `sales.csv`

These files provide customer, product, store, and sales transaction information.

### 3.2 Application and Control Layer

**`main.py`**

- Acts as the application's entry point.
- Starts the application workflow.
- Connects the user to the available application operations.

**`src/cli.py`**

- Provides the command-line interface.
- Allows the user to select available operations, such as ETL execution and analytics.

**`src/config.py`**

- Loads application configuration.
- Uses environment variables for database settings.
- Keeps sensitive configuration values outside the source code.

### 3.3 Data Processing Layer

**`src/source_loader.py`**

- Handles loading source data from the input files.
- Makes source records available to the processing pipeline.

**`src/data_transformer.py`**

- Handles data transformation.
- Prepares source records for validation and warehouse loading.

**`src/data_validator.py`**

- Checks data quality and validation rules.
- Identifies invalid records before warehouse loading.

**`src/data_quality_report.py`**

- Supports data quality reporting.
- Helps document source-data profiling and warehouse quality results.

### 3.4 Data Warehouse Loading Layer

**`src/db_connection.py`**

- Provides database connectivity.
- Uses the configured PostgreSQL connection settings.

**`src/dimension_manager.py`**

- Manages dimension-table loading and related dimension operations.

**`src/scd_handler.py`**

- Handles Slowly Changing Dimension Type 2 logic.
- Maintains historical customer dimension records when tracked customer attributes change.

**`src/fact_manager.py`**

- Handles fact-table loading operations.
- Stores sales transaction measures and their dimension references.

**`src/warehouse_loader.py`**

- Reserved in the project structure for warehouse-loading responsibilities.
- Its implementation should not be assumed to contain functionality unless it is populated and verified.

### 3.5 Analytics and Reporting Layer

The analytics layer uses SQL queries against the warehouse to produce retail business summaries.

The project includes:

- `sql/analytics_queries.sql` — analytical SQL queries.
- `reports/analytics/analytical_report.md` — analytical results.
- `reports/data_quality/` — data quality and source documentation.

## 4. Data Warehouse Architecture

The project uses a star schema with the following tables:

- `dim_customer`
- `dim_product`
- `dim_store`
- `dim_date`
- `fact_sales`

The dimension tables provide descriptive information about retail entities. The fact table stores sales transactions and connects to the relevant dimensions through foreign keys.

### Logical Star Schema

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_SALES : identifies
    DIM_PRODUCT ||--o{ FACT_SALES : describes
    DIM_STORE ||--o{ FACT_SALES : occurs_at
    DIM_DATE ||--o{ FACT_SALES : records

    DIM_CUSTOMER {
        integer customer_key PK
    }

    DIM_PRODUCT {
        integer product_key PK
    }

    DIM_STORE {
        integer store_key PK
    }

    DIM_DATE {
        integer date_key PK
    }

    FACT_SALES {
        integer customer_key FK
        integer product_key FK
        integer store_key FK
        integer date_key FK
    }
```

This is a logical relationship diagram. Refer to the SQL schema for the exact column definitions, data types, constraints, and key names.

## 5. Slowly Changing Dimension Type 2

The project uses SCD Type 2 handling for customer dimension history.

When a tracked customer attribute changes, the Type 2 approach preserves the previous version and creates a new version of the customer record.

This supports historical analysis using the customer attributes that were valid for a particular period.

The exact tracking columns and implementation rules are defined by the database schema and SCD handler.

## 6. Technology Stack

- **Python:** Application logic and ETL processing.
- **PostgreSQL:** Relational data warehouse.
- **SQL:** Schema creation, data operations, and analytics.
- **SQLAlchemy:** Database interaction.
- **Psycopg:** PostgreSQL database driver.
- **python-dotenv:** Environment-based configuration.
- **pytest:** Automated testing.

## 7. Project Architecture Benefits

- Modular responsibilities make the codebase easier to maintain.
- Separate processing stages make the ETL workflow easier to understand.
- Data validation helps identify quality problems before warehouse loading.
- A star schema supports analytical queries.
- SCD Type 2 preserves customer history.
- Separate analytics queries and reports make warehouse outputs easier to review.

## 8. Related Documentation

- [ETL Workflow](etl_workflow.md)
- [Database Schema](database_schema.md)

