-- Day 3: Indexing experiment

-- Remove only our experimental table if it already exists.
DROP TABLE IF EXISTS d3_lab.index_lab_orders;

-- Generate 100,000 test records.
CREATE TABLE d3_lab.index_lab_orders AS
SELECT
    g AS id,
    (g % 10000) + 1 AS customer_id,

    CASE
        WHEN g % 10 = 0 THEN 'pending'
        ELSE 'completed'
    END AS status,

    (g % 50000) + 100 AS amount,

    TIMESTAMP '2026-01-01 00:00:00'
        + g * INTERVAL '1 minute' AS created_at

FROM generate_series(1, 100000) AS g;

-- Collect table statistics.
ANALYZE d3_lab.index_lab_orders;

-- Verify the dataset.
SELECT COUNT(*) AS total_records
FROM d3_lab.index_lab_orders;

-- Step 1: Query before indexing

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM d3_lab.index_lab_orders
WHERE customer_id = 4242;


-- Step 2: Create the index

CREATE INDEX idx_index_lab_orders_customer_id
ON d3_lab.index_lab_orders(customer_id);


-- Step 3: Refresh table statistics

ANALYZE d3_lab.index_lab_orders;


-- Step 4: Query after indexing

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM d3_lab.index_lab_orders
WHERE customer_id = 4242;

SELECT
    pg_size_pretty(
        pg_relation_size('d3_lab.index_lab_orders')
    ) AS table_size,

    pg_size_pretty(
        pg_relation_size('d3_lab.idx_index_lab_orders_customer_id')
    ) AS index_size;


    EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM d3_lab.index_lab_orders
WHERE customer_id BETWEEN 1 AND 7000;



-- DAY 3 INDEXING EXPERIMENT: OBSERVATIONS

-- Dataset: 100,000 records.

-- Before index:
-- Scan: Sequential Scan
-- Rows returned: 10
-- Rows removed: 99,990
-- Execution time: 2.276 ms

-- After index:
-- Scan: Bitmap Index Scan + Bitmap Heap Scan
-- Rows returned: 10
-- Execution time: 0.050 ms

-- Storage:
-- Table: 6144 KB
-- Index: 936 KB

-- Broad query:
-- Condition: customer_id BETWEEN 1 AND 7000
-- Rows returned: 70,000
-- Scan: Sequential Scan
-- Rows removed: 30,000
-- Execution time: 5.592 ms

-- Learning:
-- A selective lookup benefited from the index.
-- A broad query used a Sequential Scan because
-- retrieving a large portion of the table made
-- a sequential scan more attractive to the planner.