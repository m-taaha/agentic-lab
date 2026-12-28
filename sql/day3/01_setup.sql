DROP SCHEMA IF EXISTS d3_lab CASCADE;
CREATE SCHEMA d3_lab;

CREATE TABLE d3_lab.customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL
);

CREATE TABLE d3_lab.products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(100) NOT NULL,
    price NUMERIC(10, 2) NOT NULL
);

CREATE TABLE d3_lab.orders (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES d3_lab.customers(id),
    order_date DATE NOT NULL,
    status VARCHAR(30) NOT NULL
);

CREATE TABLE d3_lab.order_items (
    id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES d3_lab.orders(id),
    product_id INT NOT NULL REFERENCES d3_lab.products(id),
    quantity INT NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL
);

INSERT INTO d3_lab.customers (name, city) VALUES
('Aisha Khan', 'Delhi'),
('Rahul Mehta', 'Mumbai'),
('Sara Ali', 'Delhi'),
('Arjun Rao', 'Bengaluru'),
('Neha Sharma', 'Mumbai'),
('Kabir Das', 'Hyderabad');

INSERT INTO d3_lab.products (name, category, price) VALUES
('Laptop', 'Electronics', 75000),
('Mouse', 'Accessories', 1200),
('Keyboard', 'Accessories', 2500),
('Monitor', 'Electronics', 18000),
('Chair', 'Furniture', 8500);

INSERT INTO d3_lab.orders
(customer_id, order_date, status) VALUES
(1, '2026-01-05', 'completed'),
(2, '2026-01-07', 'completed'),
(1, '2026-01-12', 'pending'),
(3, '2026-01-15', 'completed'),
(4, '2026-01-20', 'cancelled'),
(2, '2026-02-02', 'completed'),
(5, '2026-02-05', 'completed'),
(3, '2026-02-10', 'completed'),
(1, '2026-02-15', 'completed');

INSERT INTO d3_lab.order_items
(order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 75000),
(1, 2, 2, 1200),
(2, 4, 1, 18000),
(2, 3, 1, 2500),
(3, 5, 1, 8500),
(4, 1, 1, 75000),
(5, 5, 2, 8500),
(6, 3, 2, 2500),
(6, 2, 1, 1200),
(7, 4, 2, 18000),
(8, 5, 1, 8500),
(8, 2, 1, 1200),
(9, 1, 1, 75000),
(9, 4, 1, 18000);