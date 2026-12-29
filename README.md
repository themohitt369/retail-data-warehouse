# Retail Data Warehouse

A Python and PostgreSQL-based data engineering project that builds a retail data warehouse using ETL pipelines, dimensional modelling, data validation, and analytical SQL queries.

## Project Overview

The Retail Data Warehouse is designed to consolidate retail data from multiple CSV source files into a centralized PostgreSQL data warehouse.

The project implements an ETL workflow to extract, validate, transform, and load customer, product, store, and sales data into a dimensional model. It also includes analytical queries and data quality reporting to support structured business analysis.

The project uses a **star schema** with dimension tables and a central fact table.

## Project Objectives

- Build a structured retail data warehouse using PostgreSQL.
- Implement an end-to-end ETL pipeline using Python.
- Validate source data before loading it into the warehouse.
- Transform raw retail data into warehouse-ready records.
- Implement Slowly Changing Dimension (SCD) Type 2 for customer history.
- Load fact and dimension tables while maintaining referential integrity.
- Generate data quality and analytical reports.
- Execute project operations through an interactive command-line interface.

## Key Features

- **CSV Data Extraction:** Reads customer, product, store, and sales datasets.
- **Data Validation:** Checks required fields, duplicate identifiers, dates, numeric values, and foreign key references.
- **Data Transformation:** Converts and maps source records into warehouse-compatible structures.
- **Dimensional Modelling:** Implements a star schema with four dimension tables and one fact table.
- **SCD Type 2:** Maintains historical customer records when tracked customer attributes change.
- **Fact Loading:** Resolves dimension keys and loads sales transactions.
- **ETL Orchestration:** Coordinates the extraction, validation, transformation, and loading workflow.
- **Data Quality Reporting:** Generates source and warehouse quality reports.
- **Analytical SQL:** Executes business analysis queries.
- **Interactive CLI:** Provides menu-based execution of ETL and analytics operations.
- **Automated Testing:** Includes tests for core data processing, loading logic, and pipeline error handling.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development and application logic |
| PostgreSQL | Relational data warehouse |
| SQL | Schema creation and analytical queries |
| SQLAlchemy | Database connectivity and SQL execution |
| Psycopg | PostgreSQL database driver |
| Python-dotenv | Environment variable configuration |
| Pytest | Automated testing |

## Data Sources

The project uses four CSV files stored in `data/raw/`.

| Source file | Description | Records |
|---|---|---:|
| customers.csv | Customer information | 10 |
| products.csv | Product information | 10 |
| stores.csv | Store information | 5 |
| sales.csv | Retail sales transactions | 30 |
| **Total** | | **55** |

These are illustrative sample datasets, not real customer or business records.

## Data Warehouse Design

The warehouse follows a star schema.

### Dimension Tables

| Table | Description |
|---|---|
| dim_customer | Customer attributes and historical versions |
| dim_product | Product details, category, brand, and pricing |
| dim_store | Store information and location details |
| dim_date | Calendar attributes derived from sales dates |

### Fact Table

| Table | Description |
|---|---|
| fact_sales | Sales transactions, dimension keys, quantity, pricing, discounts, and payment method |

### Slowly Changing Dimension

The customer dimension uses **SCD Type 2** to preserve historical versions of tracked customer attributes.

When tracked attributes change, the previous version is closed and a new current version is inserted. Unchanged customer records are not unnecessarily versioned.

## ETL Workflow

The project follows this processing sequence:

1. **Extraction:** Read the four source CSV datasets.
2. **Validation:** Check source records for data quality issues.
3. **Transformation:** Convert source values and prepare warehouse records.
4. **Dimension Loading:** Load customer, product, store, and date dimensions.
5. **Fact Loading:** Resolve dimension keys and insert sales transactions.
6. **Data Quality Reporting:** Generate a warehouse quality report.
7. **Analytics:** Execute analytical SQL queries and generate a Markdown report.

## Project Structure

```text
retail-data-warehouse/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── logs/
│
├── reports/
│   ├── analytics/
│   │   └── analytical_report.md
│   └── data_quality/
│       ├── source_profile.md
│       ├── source_to_target_mapping.md
│       └── warehouse_quality_report.md
│
├── screenshots/
│
├── sql/
│   ├── 01_create_star_schema.sql
│   ├── analytics_queries.sql
│   └── verification_queries.sql
│
├── src/
│   ├── analytics.py
│   ├── cli.py
│   ├── config.py
│   ├── data_quality_report.py
│   ├── data_transformer.py
│   ├── data_validator.py
│   ├── db_connection.py
│   ├── dimension_manager.py
│   ├── fact_manager.py
│   ├── main.py
│   ├── scd_handler.py
│   ├── source_loader.py
│   └── warehouse_loader.py
│
├── tests/
│   ├── test_data_transformer.py
│   ├── test_data_validator.py
│   ├── test_fact_manager.py
│   ├── test_pipeline_error_handling.py
│   ├── test_scd_handler.py
│   ├── test_source_loader.py
│   └── verify_setup.py
│
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Prerequisites

- Python installed on your system
- PostgreSQL installed and running
- Git (for repository management)

### 2. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd retail-data-warehouse
```

### 3. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .retail_warehouse_venv

.\.retail_warehouse_venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Create the Database

Create a PostgreSQL database named:

```text
retail_warehouse
```

You can create it through pgAdmin or PostgreSQL command-line tools.

### 6. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as the template.

Configure the following variables with your own local PostgreSQL credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_warehouse
DB_USER=postgres
DB_PASSWORD=your_local_database_password
```

Do not commit `.env` or expose database credentials.

### 7. Create the Warehouse Schema

Execute the SQL script:

```text
sql/01_create_star_schema.sql
```

Run it against the `retail_warehouse` database using pgAdmin Query Tool or an appropriate PostgreSQL client.

## Running the Application

Activate the project virtual environment and run:

```powershell
python main.py
```

The application provides an interactive menu.

### Available Operations

| Menu option | Operation |
|---|---|
| 1 | Run ETL Pipeline |
| 2 | Run Analytics |
| 3 | Run All (ETL + Analytics) |
| 0 | Exit |

Select the required operation from the terminal menu.

## Running Automated Tests

Execute the test suite from the project root:

```powershell
python -m pytest -v
```

The tests cover:

- CSV extraction and source file errors
- Data validation
- Data transformation
- Customer SCD Type 2 logic
- Fact table loading logic
- Pipeline validation failure and unexpected exception handling

Database operations in mock-based tests are simulated where applicable; passing these tests does not independently prove every live PostgreSQL integration scenario.

## Generated Reports

The application generates Markdown reports.

| Report | Location |
|---|---|
| Analytical Report | `reports/analytics/analytical_report.md` |
| Source Data Profile | `reports/data_quality/source_profile.md` |
| Source-to-Target Mapping | `reports/data_quality/source_to_target_mapping.md` |
| Warehouse Quality Report | `reports/data_quality/warehouse_quality_report.md` |

The analytical report contains business analysis such as monthly sales, category performance, top products, top customers, store performance, payment analysis, discount analysis, and customer purchase frequency.

## Sample Warehouse Results

The sample dataset contains:

- 30 sales transactions
- 46 units sold
- Gross sales: 391,600.00
- Total discounts: 15,450.00
- Net sales: 376,150.00

These figures represent the demonstrated sample dataset, not real-world business performance.

## Screenshots

Project execution and output screenshots will be added here.

<!-- Add actual screenshot links after capturing the screenshots in Task 6. -->

## Skills Demonstrated

- Python Programming
- ETL Pipeline Development
- Data Cleaning and Validation
- Data Transformation
- PostgreSQL
- SQL Query Development
- Data Warehousing
- Dimensional Modelling
- Star Schema Design
- Slowly Changing Dimensions (SCD Type 2)
- Database Connectivity
- Data Quality Management
- Analytical Reporting
- Automated Testing
- Git and GitHub

## Future Improvements

Potential extensions include:

- Incremental data loading
- Automated ETL scheduling
- Advanced data pipeline monitoring
- Cloud-based data warehouse deployment
- Larger and more realistic retail datasets

## Disclaimer

This project is developed for educational and portfolio purposes. The included datasets are illustrative sample data and should not be interpreted as actual retail business records.

## Author

**Mohit Pal**

B.Tech — Computer Science and Engineering