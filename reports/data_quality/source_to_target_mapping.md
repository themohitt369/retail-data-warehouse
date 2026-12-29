
# Source-to-Target Mapping
## Retail Data Warehouse

### 1. Source Datasets

| Source File | Rows | Columns |
|---|---:|---:|
| customers.csv | 10 | 9 |
| products.csv | 10 | 6 |
| stores.csv | 5 | 6 |
| sales.csv | 30 | 9 |
| Total | 55 | 30 |

All source datasets were successfully profiled.

### 2. Customer Dimension — dim_customer

| Source Column | Target Column | Transformation |
|---|---|---|
| customer_id | customer_id | Direct mapping |
| first_name + last_name | customer_name | Concatenate names |
| email | email | Direct mapping |
| gender | gender | Direct mapping |
| city | city | Direct mapping |
| state | state | Direct mapping |
| country | country | Direct mapping |
| signup_date | effective_start_date | Initial effective date |
| — | effective_end_date | NULL for current record |
| — | is_current | TRUE for current record |

SCD Type: Type 2

### 3. Product Dimension — dim_product

| Source Column | Target Column | Transformation |
|---|---|---|
| product_id | product_id | Direct mapping |
| product_name | product_name | Direct mapping |
| category | category | Direct mapping |
| brand | brand | Direct mapping |
| unit_price | current_price | Direct mapping |
| cost_price | cost_price | Direct mapping |

SCD Type: Type 1

### 4. Store Dimension — dim_store

| Source Column | Target Column | Transformation |
|---|---|---|
| store_id | store_id | Direct mapping |
| store_name | store_name | Direct mapping |
| city | city | Direct mapping |
| state | state | Direct mapping |
| country | country | Direct mapping |
| store_type | store_type | Direct mapping |
| — | region | NULL; source has no region field |

### 5. Date Dimension — dim_date

Source: sales.csv

| Source Column | Target Column | Transformation |
|---|---|---|
| sale_date | full_date | Convert to DATE |
| sale_date | date_key | YYYYMMDD integer |
| sale_date | day | Extract day |
| sale_date | month | Extract month |
| sale_date | quarter | Derive quarter |
| sale_date | year | Extract year |
| sale_date | weekday | Derive weekday name |

### 6. Sales Fact — fact_sales

| Source Column | Target Column | Transformation |
|---|---|---|
| sale_id | order_id | Direct mapping |
| sale_date | date_key | Lookup dim_date |
| customer_id | customer_key | Lookup dim_customer |
| product_id | product_key | Lookup dim_product |
| store_id | store_key | Lookup dim_store |
| quantity | quantity | Direct mapping |
| unit_price | unit_price | Direct mapping |
| discount_amount | discount_amount | Direct mapping |
| payment_method | payment_method | Direct mapping |
| — | total_amount | Generated: quantity × unit_price |
| — | net_amount | Generated: total_amount − discount_amount |

Fact Grain: One row per sales transaction line.

### 7. Data Quality Observations

- Total source records: 55
- Duplicate full rows: 0
- Missing values: 0
- Blank rows: 0
- Duplicate headers: 0
- All expected source files were successfully profiled.

### 8. Important Design Decisions

1. Customer dimension uses SCD Type 2 to preserve historical customer changes.
2. Product dimension uses SCD Type 1.
3. Date dimension is derived from distinct sales dates.
4. Store region remains NULL because the source dataset does not provide region information.
5. Transaction-level selling price is taken from sales.csv.
6. Discount and payment method are retained for sales analysis.
7. Total and net sales amounts are calculated by PostgreSQL generated columns.

### 9. Profiling Limitation

Source profiling confirms file structure, observed data types, missing values and duplicate full rows. Primary-key, foreign-key and business-rule validation will be handled in the data validation stage.

---
