# Database Schema & Data Model

## 1. Overview

The Retail Data Warehouse uses PostgreSQL as its relational database management system. It follows a **Star Schema** design to organize retail sales data for analytical queries and reporting.

The warehouse contains five core tables:

- `dim_customer`
- `dim_product`
- `dim_store`
- `dim_date`
- `fact_sales`

The dimension tables provide descriptive information, while the fact table stores measurable sales transactions.

## 2. Star Schema Design

The `fact_sales` table is the central fact table. It connects to four dimension tables through foreign keys.

### Dimension Tables

| Table | Primary Key | Purpose |
|---|---|---|
| dim_customer | customer_key | Customer information and historical versions |
| dim_product | product_key | Product names, categories and prices |
| dim_store | store_key | Store and geographical information |
| dim_date | date_key | Calendar attributes |

### Fact Table

| Table | Primary Key | Purpose |
|---|---|---|
| fact_sales | sales_key | Stores sales transaction measurements and dimension references |

## 3. Fact Table Grain

The grain of `fact_sales` is:

**One row per sales order-line item.**

Each record represents a product sold as part of an order, associated with a customer, store and transaction date.

### Measures

- `quantity`: Number of units sold.
- `unit_price`: Price per unit.
- `total_amount`: Gross sales amount.
- `discount_amount`: Discount applied to the sale.
- `net_amount`: Sales amount after discount.

Business calculations:

```text
Gross Sales = Quantity × Unit Price

Net Sales = Gross Sales − Discount Amount
```

## 4. Dimension Table Details

### 4.1 dim_customer

Stores customer information and preserves historical changes using Slowly Changing Dimension Type 2.

Important columns:

- `customer_key`: Surrogate primary key.
- `customer_id`: Original customer identifier.
- `customer_name`: Customer name.
- `email`: Customer email.
- `city`: Customer city.
- `state`: Customer state.
- `effective_start_date`: Beginning of a record's validity.
- `effective_end_date`: End of a record's validity.
- `is_current`: Indicates whether the record is the current version.

A partial unique index ensures that only one current version exists for each `customer_id`.

### 4.2 dim_product

Stores product information.

Important columns:

- `product_key`: Surrogate primary key.
- `product_id`: Unique source product identifier.
- `product_name`: Product name.
- `category`: Product category.
- `current_price`: Current product price.

Product changes use Slowly Changing Dimension Type 1, meaning existing values are overwritten rather than historically preserved.

### 4.3 dim_store

Stores store-related information.

Important columns:

- `store_key`: Surrogate primary key.
- `store_id`: Unique source store identifier.
- `store_name`: Store name.
- `region`: Store region.
- `city`: Store city.
- `state`: Store state.

### 4.4 dim_date

Stores calendar information used for time-based analysis.

Important columns:

- `date_key`: Integer primary key in YYYYMMDD format.
- `full_date`: Actual calendar date.
- `day`: Day of the month.
- `month`: Month number.
- `quarter`: Calendar quarter.
- `year`: Calendar year.
- `weekday`: Day of the week.

This dimension supports daily, monthly, quarterly and yearly sales analysis.

## 5. Fact Table Details

### fact_sales

Stores retail sales records and references the four dimension tables.

Important columns:

- `sales_key`: Surrogate primary key.
- `order_id`: Source order identifier.
- `date_key`: Foreign key referencing `dim_date`.
- `customer_key`: Foreign key referencing `dim_customer`.
- `product_key`: Foreign key referencing `dim_product`.
- `store_key`: Foreign key referencing `dim_store`.
- `quantity`: Units sold.
- `unit_price`: Unit selling price.
- `total_amount`: Generated gross sales amount.
- `discount_amount`: Discount applied.
- `net_amount`: Net sales amount after discount.

## 6. Table Relationships

The fact table has four many-to-one relationships:

- `fact_sales.date_key` → `dim_date.date_key`
- `fact_sales.customer_key` → `dim_customer.customer_key`
- `fact_sales.product_key` → `dim_product.product_key`
- `fact_sales.store_key` → `dim_store.store_key`

Each dimension record can be associated with multiple sales records.

Foreign key constraints use `ON DELETE RESTRICT` to prevent deleting dimension records referenced by sales transactions.

## 7. Slowly Changing Dimensions

### SCD Type 2 — Customer

Customer history is preserved when tracked customer attributes change.

A new customer version receives a new surrogate key. The previous version is marked as no longer current, and the new version is marked current.

Important tracking columns:

- `effective_start_date`
- `effective_end_date`
- `is_current`

### SCD Type 1 — Product

Product changes overwrite existing attribute values. Previous values are not retained as historical versions.

## 8. Data Integrity and Indexing

The schema includes constraints to maintain data quality:

- Primary key constraints.
- Foreign key constraints.
- Unique constraints.
- Check constraints for valid dates, positive quantities and non-negative prices.
- A partial unique index for current customer records.

Indexes are created on the four foreign key columns of `fact_sales` to support common analytical joins.

## 9. Database Verification

The project includes `sql/verification_queries.sql`, which provides checks for:

- Warehouse table record counts.
- Customer SCD Type 2 versions.
- Duplicate order identifiers.
- Foreign key integrity.
- Gross and net sales calculations.
- Final sales summary.

## 10. Schema Implementation Note

The current `sql/01_create_star_schema.sql` defines `total_amount` as a generated column but does not declare `discount_amount` or `net_amount` in `fact_sales`.

However, the ETL implementation and analytical SQL reference both discount and net sales fields.

Therefore, the schema creation script and implemented ETL/reporting logic must remain consistent. The actual database definition should be checked before treating these two fields as part of the verified physical schema.

---

**Database:** PostgreSQL  
**Data Model:** Star Schema  
**Fact Table:** fact_sales  
**Customer History:** SCD Type 2  
**Product Updates:** SCD Type 1