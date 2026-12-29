# Installation & Execution Guide

## 1. Prerequisites

Before setting up the Retail Data Warehouse project, ensure the following software is installed:

- Python 3.10 or later
- PostgreSQL
- pgAdmin 4 (optional, for graphical database management)
- Git
- Visual Studio Code (optional, for editing the project)

Basic knowledge of Python, SQL and PostgreSQL is helpful.

## 2. Get the Project

Clone the repository:

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Navigate to the project directory:

```powershell
cd retail-data-warehouse
```

Replace the repository URL with the actual GitHub repository URL.

## 3. Create a Python Virtual Environment

Create a project-specific virtual environment:

```powershell
python -m venv .retail_warehouse_venv
```

Activate it:

```powershell
.\.retail_warehouse_venv\Scripts\Activate.ps1
```

After activation, the terminal should display:

```text
(.retail_warehouse_venv)
```

If PowerShell blocks script execution, use this command for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

## 4. Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

Verify the installed packages:

```powershell
pip list
```

## 5. Configure PostgreSQL

### 5.1 Create the Database

Start PostgreSQL and open pgAdmin or another PostgreSQL client.

Create a database named:

```sql
CREATE DATABASE retail_warehouse;
```

### 5.2 Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as the template.

Configure the following variables with your local PostgreSQL credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_warehouse
DB_USER=your_postgresql_username
DB_PASSWORD=your_postgresql_password
```

Replace the username and password with your actual PostgreSQL credentials.

**Security:** Never commit `.env` or expose database passwords in public repositories. The `.env` file should remain excluded through `.gitignore`.

## 6. Initialize the Database Schema

Open the following SQL file:

```text
sql/01_create_star_schema.sql
```

Execute its SQL statements using pgAdmin's Query Tool or another PostgreSQL SQL client connected to `retail_warehouse`.

The script creates the warehouse's dimension tables, fact table, constraints and indexes.

The main tables are:

- `dim_customer`
- `dim_product`
- `dim_store`
- `dim_date`
- `fact_sales`

## 7. Run the Application

From the project root, with the virtual environment activated, execute:

```powershell
python main.py
```

The application displays a command-line menu.

### Available Operations

| Option | Operation |
|---|---|
| 1 | Run ETL Pipeline |
| 2 | Run Analytics |
| 3 | Run All (ETL + Analytics) |
| 0 | Exit |

Enter the required option and follow the terminal instructions.

### Recommended Execution

For a complete execution:

1. Start the application.
2. Select option `3` to run the complete workflow.
3. Allow the ETL pipeline to process and load the warehouse data.
4. Review the analytical results.
5. Exit using option `0`.

## 8. Run Automated Tests

The project uses pytest for automated testing.

Execute the complete test suite:

```powershell
python -m pytest -v
```

The tests cover important project components, including:

- Source data loading
- Data validation
- Data transformation
- SCD Type 2 handling
- Fact table loading
- Pipeline error handling

The completed development test run reported **37 passing tests**.

## 9. Database Verification

The project includes:

```text
sql/verification_queries.sql
```

Execute its queries against the `retail_warehouse` database to inspect:

- Warehouse table record counts
- Customer historical versions
- Duplicate order identifiers
- Foreign key integrity
- Sales amount calculations
- Final sales summary

## 10. Project Reports

The project generates and maintains analytical and data quality documentation in the `reports/` directory.

Important reports include:

| Report | Description |
|---|---|
| `analytical_report.md` | Retail sales analysis |
| `source_profile.md` | Source dataset profiling |
| `source_to_target_mapping.md` | Source-to-warehouse mapping |
| `warehouse_quality_report.md` | Warehouse data quality results |

## 11. Troubleshooting

### Python is not recognized

Verify the Python installation:

```powershell
python --version
```

If Python is not recognized, check its installation and PATH configuration.

### Virtual environment activation fails

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the virtual environment again.

### Database connection fails

Check:

- PostgreSQL service is running.
- Database `retail_warehouse` exists.
- `.env` contains the correct connection settings.
- PostgreSQL username and password are correct.
- The configured port is correct.

### Missing Python packages

Run:

```powershell
pip install -r requirements.txt
```

### SQL or table errors

Verify that the schema has been initialized in the correct database and that the required tables and columns exist.

## 12. Important Implementation Note

The current `sql/01_create_star_schema.sql` file defines `total_amount` but does not declare `discount_amount` and `net_amount` in `fact_sales`, although the ETL and analytics components reference those fields.

For a fresh installation, ensure the physical database schema includes all columns required by the implemented pipeline before running the complete workflow.

---

**Project:** Retail Data Warehouse  
**Database:** PostgreSQL  
**Language:** Python  
**Execution Interface:** Command-Line Interface (CLI)  
**Testing Framework:** pytest