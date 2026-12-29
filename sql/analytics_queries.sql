
-- =========================================================
-- RETAIL DATA WAREHOUSE
-- ANALYTICAL SQL QUERIES
-- =========================================================


-- QUERY: monthly_sales
-- 1. Monthly Sales Performance

SELECT
    d.year,
    d.month,
    TO_CHAR(d.full_date, 'YYYY-MM') AS sales_month,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity) AS units_sold,
    ROUND(SUM(f.total_amount), 2) AS gross_sales,
    ROUND(SUM(f.discount_amount), 2) AS total_discount,
    ROUND(SUM(f.net_amount), 2) AS net_sales
FROM fact_sales f
JOIN dim_date d
    ON f.date_key = d.date_key
GROUP BY
    d.year,
    d.month,
    TO_CHAR(d.full_date, 'YYYY-MM')
ORDER BY
    d.year,
    d.month;


-- QUERY: category_performance
-- 2. Product Category Performance

SELECT
    p.category,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity) AS units_sold,
    ROUND(SUM(f.net_amount), 2) AS net_sales
FROM fact_sales f
JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY
    p.category
ORDER BY
    net_sales DESC;


-- QUERY: top_products
-- 3. Top-Selling Products

SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(f.quantity) AS units_sold,
    COUNT(DISTINCT f.order_id) AS total_orders,
    ROUND(SUM(f.net_amount), 2) AS net_sales
FROM fact_sales f
JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY
    p.product_id,
    p.product_name,
    p.category
ORDER BY
    units_sold DESC,
    net_sales DESC
LIMIT 10;


-- QUERY: top_customers
-- 4. Top Customers by Net Sales

SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    c.state,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity) AS units_purchased,
    ROUND(SUM(f.net_amount), 2) AS total_spent
FROM fact_sales f
JOIN dim_customer c
    ON f.customer_key = c.customer_key
GROUP BY
    c.customer_id,
    c.customer_name,
    c.city,
    c.state
ORDER BY
    total_spent DESC
LIMIT 10;


-- QUERY: store_performance
-- 5. Store Performance

SELECT
    s.store_id,
    s.store_name,
    s.city,
    s.state,
    s.store_type,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity) AS units_sold,
    ROUND(SUM(f.net_amount), 2) AS net_sales
FROM fact_sales f
JOIN dim_store s
    ON f.store_key = s.store_key
GROUP BY
    s.store_id,
    s.store_name,
    s.city,
    s.state,
    s.store_type
ORDER BY
    net_sales DESC;


-- QUERY: payment_analysis
-- 6. Payment Method Analysis

SELECT
    f.payment_method,
    COUNT(DISTINCT f.order_id) AS total_orders,
    ROUND(SUM(f.net_amount), 2) AS net_sales,
    ROUND(
        AVG(f.net_amount),
        2
    ) AS average_order_value
FROM fact_sales f
GROUP BY
    f.payment_method
ORDER BY
    net_sales DESC;


-- QUERY: discount_analysis
-- 7. Discount Impact Analysis

SELECT
    COUNT(DISTINCT f.order_id) AS total_orders,
    ROUND(SUM(f.total_amount), 2) AS gross_sales,
    ROUND(SUM(f.discount_amount), 2) AS total_discount,
    ROUND(SUM(f.net_amount), 2) AS net_sales,
    ROUND(
        100.0 * SUM(f.discount_amount)
        / NULLIF(SUM(f.total_amount), 0),
        2
    ) AS discount_percentage
FROM fact_sales f;


-- QUERY: customer_frequency
-- 8. Customer Purchase Frequency

SELECT
    c.customer_id,
    c.customer_name,
    COUNT(DISTINCT f.order_id) AS purchase_count,
    ROUND(SUM(f.net_amount), 2) AS total_spent,
    ROUND(
        AVG(f.net_amount),
        2
    ) AS average_order_value
FROM fact_sales f
JOIN dim_customer c
    ON f.customer_key = c.customer_key
GROUP BY
    c.customer_id,
    c.customer_name
ORDER BY
    purchase_count DESC,
    total_spent DESC;
