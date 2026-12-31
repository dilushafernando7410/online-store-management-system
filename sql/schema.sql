-- Online Store Management System - PostgreSQL schema
--
-- 1. Create the database first (run once, from the "postgres" database):
--      CREATE DATABASE online_store;
-- 2. Then run this script inside it:
--      psql -U postgres -d online_store -f sql/schema.sql

BEGIN;

CREATE TABLE categories (
    category_id    INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_name  VARCHAR(100) NOT NULL UNIQUE,
    description    TEXT,
    created_date   TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- One category has many products.
CREATE TABLE products (
    product_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_name    VARCHAR(150)   NOT NULL,
    description     TEXT,
    price           NUMERIC(10, 2) NOT NULL CHECK (price > 0),
    stock_quantity  INTEGER        NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    category_id     INTEGER        NOT NULL
                    REFERENCES categories (category_id) ON DELETE RESTRICT,
    created_date    TIMESTAMPTZ    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE customers (
    customer_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name         VARCHAR(150) NOT NULL,
    email             VARCHAR(255) NOT NULL UNIQUE,
    contact_number    VARCHAR(20)  NOT NULL,
    delivery_address  TEXT         NOT NULL,
    created_date      TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- One customer has many orders.
CREATE TABLE orders (
    order_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id   INTEGER        NOT NULL
                  REFERENCES customers (customer_id) ON DELETE RESTRICT,
    order_date    TIMESTAMPTZ    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount  NUMERIC(18, 2) NOT NULL CHECK (total_amount >= 0),
    order_status  VARCHAR(20)    NOT NULL DEFAULT 'Pending'
                  CHECK (order_status IN ('Pending', 'Confirmed', 'Processing',
                                          'Shipped', 'Delivered', 'Cancelled'))
);

-- Links orders and products: one order has many items,
-- and one product can appear in the items of many orders.
CREATE TABLE order_items (
    order_item_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id       INTEGER        NOT NULL
                   REFERENCES orders (order_id) ON DELETE CASCADE,
    product_id     INTEGER        NOT NULL
                   REFERENCES products (product_id) ON DELETE RESTRICT,
    quantity       INTEGER        NOT NULL CHECK (quantity > 0),
    unit_price     NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0),
    subtotal       NUMERIC(18, 2) NOT NULL,
    CHECK (subtotal = quantity * unit_price),
    UNIQUE (order_id, product_id)
);

-- PostgreSQL does not index foreign keys automatically.
CREATE INDEX idx_products_category_id   ON products (category_id);
CREATE INDEX idx_orders_customer_id     ON orders (customer_id);
CREATE INDEX idx_order_items_product_id ON order_items (product_id);

COMMIT;
