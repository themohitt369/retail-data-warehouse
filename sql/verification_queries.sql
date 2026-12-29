-- ============================================
-- RETAIL DATA WAREHOUSE
-- FINAL DATABASE VERIFICATION
-- ============================================


-- 1. Record counts across warehouse tables

SELECT 'dim_customer' AS table_name, COUNT(*) AS record_count
FROM dim_customer

UNION ALL

SELECT 'dim_product', COUNT(*)
FROM dim_product

UNION ALL

SELECT 'dim_store', COUNT(*)
FROM dim_store

UNION ALL

SELECT 'dim_date', COUNT(*)
FROM dim_date

UNION ALL

SELECT 'fact_sales', COUNT(*)
FROM fact_sales;


-- 2. Customer SCD Type 2 verification

SELECT
    COUNT(*) AS total_customer_versions,
    COUNT(*) FILTER (WHERE is_current = TRUE) AS current_customers,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM dim_customer;


-- 3. Duplicate fact transaction check

SELECT
    order_id,
    COUNT(*) AS duplicate_count
FROM fact_sales
GROUP BY order_id
HAVING COUNT(*) > 1;


-- 4. Fact table foreign key integrity

SELECT
    COUNT(*) FILTER (
        WHERE d.date_key IS NULL
    ) AS missing_date_references,

    COUNT(*) FILTER (
        WHERE c.customer_key IS NULL
    ) AS missing_customer_references,

    COUNT(*) FILTER (
        WHERE p.product_key IS NULL
    ) AS missing_product_references,

    COUNT(*) FILTER (
        WHERE s.store_key IS NULL
    ) AS missing_store_references

FROM fact_sales f

LEFT JOIN dim_date d
    ON f.date_key = d.date_key

LEFT JOIN dim_customer c
    ON f.customer_key = c.customer_key

LEFT JOIN dim_product p
    ON f.product_key = p.product_key

LEFT JOIN dim_store s
    ON f.store_key = s.store_key;


-- 5. Generated sales amount verification

SELECT
    COUNT(*) AS total_sales_records,

    COUNT(*) FILTER (
        WHERE total_amount <> quantity * unit_price
    ) AS incorrect_gross_amounts,

    COUNT(*) FILTER (
        WHERE net_amount <> quantity * unit_price - discount_amount
    ) AS incorrect_net_amounts

FROM fact_sales;


-- 6. Final sales summary

SELECT
    COUNT(*) AS total_transactions,
    SUM(quantity) AS total_quantity,
    SUM(total_amount) AS gross_sales,
    SUM(discount_amount) AS total_discount,
    SUM(net_amount) AS net_sales
FROM fact_sales;