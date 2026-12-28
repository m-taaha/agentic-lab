SELECT d3_lab.customers.name, d3_lab.orders.id, d3_lab.orders.order_date, d3_lab.orders.status
FROM d3_lab.customers
JOIN d3_lab.orders 
ON d3_lab.orders.customer_id = d3_lab.customers.id
ORDER BY d3_lab.orders.order_date ASC;

-- show me curstomers who have placed atleast one completed order
SELECT d3_lab.customers.name, d3_lab.customers.city, d3_lab.orders.status
FROM d3_lab.customers
JOIN d3_lab.orders
ON d3_lab.orders.customer_id = d3_lab.customers.id
WHERE d3_lab.orders.status = 'completed';

-- another approach for just above task -- Show the names and cities of customers who have placed completed orders.--
SELECT d3_lab.customers.name, d3_lab.customers.city 
FROM d3_lab.customers 
WHERE d3_lab.customers.id IN (SELECT d3_lab.orders.customer_id
FROM d3_lab.orders
WHERE status = 'completed'
);


-- CTE's Common table expression same above question another approach
WITH completed_customers AS (
    SELECT d3_lab.orders.customer_id 
    FROM d3_lab.orders 
    WHERE status = 'completed'
)
SELECT d3_lab.customers.name, d3_lab.customers.city
FROM d3_lab.customers
WHERE d3_lab.customers.id IN (
    SELECT completed_customers.customer_id
    FROM completed_customers
);


-- How many orders has each customer placed?
SELECT d3_lab.orders.customer_id, COUNT(*) AS total_orders
FROM d3_lab.orders 
GROUP BY d3_lab.orders.customer_id;


-- Find customers who have placed at least 2 orders.
SELECT d3_lab.orders.customer_id, COUNT(*) AS total_orders
FROM d3_lab.orders 
GROUP BY d3_lab.orders.customer_id
HAVING COUNT(*) >= 2;


-- How much revenue has each product generated?
SELECT d3_lab.products.name, SUM(quantity * unit_price) AS total_revenue
FROM d3_lab.products
JOIN d3_lab.order_items
ON d3_lab.products.id = d3_lab.order_items.product_id
GROUP BY  d3_lab.products.name;


-- Show me the latest order placed by every customer.
WITH ranked_orders AS (
    SELECT d3_lab.orders.customer_id, d3_lab.orders.id, d3_lab.orders.order_date,
ROW_NUMBER() OVER(
    PARTITION BY d3_lab.orders.customer_id
    ORDER BY d3_lab.orders.order_date DESC, d3_lab.orders.id DESC) AS row_number
FROM d3_lab.orders
)
SELECT ranked_orders.customer_id, ranked_orders.id,  ranked_orders.order_date
FROM ranked_orders
WHERE ranked_orders.row_number = 1;


-- Rank our customers according to the number of orders they've placed.
SELECT d3_lab.orders.customer_id, COUNT (*) AS total_orders, 
RANK() OVER (ORDER BY COUNT(*) DESC)
FROM d3_lab.orders
GROUP BY d3_lab.orders.customer_id;


-- Which products perform best within each product category, ranked by their revenue?
WITH product_revenue AS (
    SELECT d3_lab.order_items.product_id, SUM (d3_lab.order_items.quantity * d3_lab.order_items.unit_price) AS revenue
    FROM d3_lab.order_items
    GROUP BY d3_lab.order_items.product_id
)
SELECT d3_lab.products.name, d3_lab.products.category, product_revenue.product_id, product_revenue.revenue,
DENSE_RANK() OVER(
    PARTITION BY d3_lab.products.category
    ORDER BY product_revenue.revenue DESC
)
FROM d3_lab.products
JOIN product_revenue
ON d3_lab.products.id = product_revenue.product_id;



-- Create a leaderboard of customers based on the total revenue they generated from completed orders."
-- The requirements:
-- 1. Show the customer's ID and name.
-- 2. Calculate how many completed orders they placed.
-- 3. Calculate their total revenue.
-- 4. Include only customers whose total revenue is at least ₹50,000.
-- 5. Rank customers by total revenue, highest first.
-- 6. Customers with equal revenue should receive the same rank, without gaps.
SELECT d3_lab.customers.id,
       d3_lab.customers.name,
       COUNT(DISTINCT orders.id) AS completed_order_count, 
       SUM(order_items.quantity * order_items.unit_price) AS total_revenue,
      DENSE_RANK() OVER (ORDER BY SUM(
                        order_items.quantity * order_items.unit_price) DESC
) AS customer_rank
FROM d3_lab.customers
JOIN d3_lab.orders ON d3_lab.orders.customer_id = d3_lab.customers.id 
JOIN d3_lab.order_items ON d3_lab.order_items.order_id = d3_lab.orders.id
WHERE d3_lab.orders.status = 'completed'
GROUP BY d3_lab.customers.id, d3_lab.customers.name
HAVING SUM(
    order_items.quantity * order_items.unit_price
) >= 50000;