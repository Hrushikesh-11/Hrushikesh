-- Analysis Query: Customer spending analysis with top products
-- Joins: customers -> orders -> order_items -> products, and payments
-- Returns: customer name, total orders, total amount spent, top product purchased
-- Sorted by highest spending

WITH customer_product_totals AS (
    -- Calculate total quantity/value per customer-product combination
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        p.product_id,
        p.name AS product_name,
        SUM(oi.quantity) AS total_quantity,
        SUM(oi.quantity * p.price) AS total_value
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    INNER JOIN products p ON oi.product_id = p.product_id
    GROUP BY c.customer_id, c.first_name, c.last_name, p.product_id, p.name
),
customer_top_products AS (
    -- Find the top product for each customer (by total value, then quantity)
    SELECT 
        customer_id,
        customer_name,
        product_name,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id 
            ORDER BY total_value DESC, total_quantity DESC
        ) AS product_rank
    FROM customer_product_totals
),
customer_summary AS (
    -- Calculate customer totals (orders and spending)
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COALESCE(SUM(pay.amount), 0) AS total_amount_spent
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN payments pay ON o.order_id = pay.order_id
    GROUP BY c.customer_id, c.first_name, c.last_name
)
-- Final result: combine customer summary with top product
SELECT 
    cs.customer_name,
    cs.total_orders,
    ROUND(cs.total_amount_spent, 2) AS total_amount_spent,
    ctp.product_name AS top_product_purchased
FROM customer_summary cs
LEFT JOIN customer_top_products ctp ON cs.customer_id = ctp.customer_id 
    AND ctp.product_rank = 1
ORDER BY cs.total_amount_spent DESC;

