import os

DB_PATH = "/data/shopdb.duckdb"
os.makedirs("/data", exist_ok=True)

import duckdb

conn = duckdb.connect(DB_PATH)

conn.executemany("", []) if False else None  # no-op

conn.execute("""
CREATE OR REPLACE TABLE orders (
    order_id   INTEGER,
    customer   VARCHAR, product VARCHAR, category VARCHAR,
    quantity   INTEGER, price INTEGER, order_date VARCHAR, city VARCHAR
)
""")

conn.execute("""
CREATE OR REPLACE TABLE products (
    product_id  INTEGER,
    name        VARCHAR, category VARCHAR, unit_price INTEGER, stock INTEGER
)
""")

conn.execute("""
CREATE OR REPLACE TABLE customers (
    customer_id INTEGER,
    full_name   VARCHAR, email VARCHAR, phone VARCHAR, city VARCHAR, joined_date VARCHAR
)
""")

orders = [
    (1,  "Nguyen Van A",  "Laptop Dell",         "Electronics", 1, 15000000, "2024-01-15", "Ho Chi Minh"),
    (2,  "Tran Thi B",   "iPhone 15",           "Electronics", 2, 25000000, "2024-01-16", "Hanoi"),
    (3,  "Le Van C",     "Nike Shoes",          "Fashion",     3,  1500000, "2024-01-17", "Da Nang"),
    (4,  "Pham Thi D",   "Samsung TV",          "Electronics", 1,  8000000, "2024-01-18", "Ho Chi Minh"),
    (5,  "Hoang Van E",  "Adidas Jacket",       "Fashion",     2,  2000000, "2024-01-19", "Hanoi"),
    (6,  "Nguyen Thi F", "MacBook Pro",         "Electronics", 1, 35000000, "2024-01-20", "Ho Chi Minh"),
    (7,  "Tran Van G",   "Running Shoes",       "Fashion",     1,  1200000, "2024-01-21", "Can Tho"),
    (8,  "Le Thi H",     "iPad Air",            "Electronics", 3, 18000000, "2024-01-22", "Hanoi"),
    (9,  "Pham Van I",   "Polo Shirt",          "Fashion",     5,   500000, "2024-01-23", "Da Nang"),
    (10, "Vu Thi J",     "Sony Headphones",     "Electronics", 2,  3000000, "2024-01-24", "Ho Chi Minh"),
    (11, "Do Van K",     "Wireless Mouse",      "Electronics", 4,   800000, "2024-02-01", "Hanoi"),
    (12, "Bui Thi L",    "Levi Jeans",          "Fashion",     2,  1800000, "2024-02-03", "Ho Chi Minh"),
    (13, "Cao Van M",    "Mechanical Keyboard", "Electronics", 1,  2500000, "2024-02-05", "Da Nang"),
    (14, "Ly Thi N",     "Zara Dress",          "Fashion",     3,  1200000, "2024-02-07", "Hanoi"),
    (15, "Dang Van O",   "Monitor 4K",          "Electronics", 1, 12000000, "2024-02-10", "Ho Chi Minh"),
]
conn.executemany(
    "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?)", orders
)

products = [
    (1,  "Laptop Dell",         "Electronics", 15000000, 50),
    (2,  "iPhone 15",           "Electronics", 25000000, 30),
    (3,  "Nike Shoes",          "Fashion",      1500000, 200),
    (4,  "Samsung TV",          "Electronics",  8000000, 25),
    (5,  "Adidas Jacket",       "Fashion",      2000000, 150),
    (6,  "MacBook Pro",         "Electronics", 35000000, 20),
    (7,  "Running Shoes",       "Fashion",      1200000, 180),
    (8,  "iPad Air",            "Electronics", 18000000, 40),
    (9,  "Polo Shirt",          "Fashion",       500000, 500),
    (10, "Sony Headphones",     "Electronics",  3000000, 100),
]
conn.executemany(
    "INSERT INTO products VALUES (?,?,?,?,?)", products
)

customers = [
    (1, "Nguyen Van A",  "vana@email.com", "0901111111", "Ho Chi Minh", "2023-06-01"),
    (2, "Tran Thi B",   "thib@email.com", "0902222222", "Hanoi",       "2023-07-15"),
    (3, "Le Van C",     "vanc@email.com", "0903333333", "Da Nang",     "2023-08-20"),
    (4, "Pham Thi D",   "thid@email.com", "0904444444", "Ho Chi Minh", "2023-09-01"),
    (5, "Hoang Van E",  "vane@email.com", "0905555555", "Hanoi",       "2023-10-10"),
    (6, "Nguyen Thi F", "thif@email.com", "0906666666", "Ho Chi Minh", "2023-11-05"),
    (7, "Tran Van G",   "vang@email.com", "0907777777", "Can Tho",     "2023-12-01"),
    (8, "Le Thi H",     "thih@email.com", "0908888888", "Hanoi",       "2024-01-10"),
]
conn.executemany(
    "INSERT INTO customers VALUES (?,?,?,?,?,?)", customers
)

conn.close()
print(f"DuckDB seed complete: {DB_PATH}")
