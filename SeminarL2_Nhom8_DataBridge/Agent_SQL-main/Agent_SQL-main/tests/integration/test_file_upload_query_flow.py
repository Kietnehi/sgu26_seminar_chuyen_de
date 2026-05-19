import io
import os
import sqlite3
import tempfile

import httpx
import pandas as pd
import pytest


IMPORT_URL = os.getenv("IMPORT_URL", "http://127.0.0.1:8003")
QUERY_URL = os.getenv("QUERY_URL", "http://127.0.0.1:8001")
USER_ID = "integration_file_flow"


def _upload_dataset(filename: str, content: bytes, content_type: str = "application/octet-stream"):
    headers = {"X-User-ID": USER_ID}
    with httpx.Client(timeout=180.0) as client:
        upload = client.post(
            f"{IMPORT_URL}/import/upload-file",
            files={"file": (filename, content, content_type)},
        )
        assert upload.status_code == 200, upload.text
        payload = upload.json()
        assert payload["success"], payload

        execute = client.post(
            f"{IMPORT_URL}/import/execute-file",
            headers=headers,
            json={
                "file_id": payload["file_id"],
                "tables": [],
                "name": f"itest_{filename}",
            },
        )
        assert execute.status_code == 200, execute.text
        execute_payload = execute.json()
        assert execute_payload["success"], execute_payload

        conns = client.get(f"{IMPORT_URL}/connections", headers=headers)
        assert conns.status_code == 200, conns.text
        conn = next(c for c in conns.json()["connections"] if c["name"] == f"itest_{filename}")

        detail = client.get(f"{IMPORT_URL}/connections/{conn['id']}", headers=headers)
        assert detail.status_code == 200, detail.text
        detail_payload = detail.json()
        params = detail_payload["connection"]
        params["mdl_manifest"] = detail_payload["mdl_manifest"]
        return conn["id"], params, execute_payload


def _cleanup(conn_id: str):
    with httpx.Client(timeout=60.0) as client:
        client.delete(f"{IMPORT_URL}/connections/{conn_id}", headers={"X-User-ID": USER_ID})


def _query(params: dict, sql: str) -> dict:
    with httpx.Client(timeout=180.0) as client:
        resp = client.post(
            f"{QUERY_URL}/execute",
            json={"sql_query": sql, "connection_params": params},
        )
        assert resp.status_code == 200, resp.text
        payload = resp.json()
        assert payload["success"], payload
        return payload


def _csv_bytes() -> bytes:
    return (
        "id,product,region,qty,price\n"
        "1,A,North,2,10.5\n"
        "2,B,South,3,7.0\n"
        "3,A,North,4,10.5\n"
        "4,C,West,5,3.0\n"
    ).encode()


def _json_bytes() -> bytes:
    return (
        '[{"id":1,"category":"food","amount":12.5},'
        '{"id":2,"category":"tech","amount":99.0},'
        '{"id":3,"category":"food","amount":20.0}]'
    ).encode()


def _xlsx_bytes() -> bytes:
    buf = io.BytesIO()
    customers = pd.DataFrame([
        {"id": 1, "name": "An", "city": "HCM"},
        {"id": 2, "name": "Binh", "city": "HN"},
    ])
    orders = pd.DataFrame([
        {"id": 10, "customer_id": 1, "total": 100.0},
        {"id": 11, "customer_id": 1, "total": 50.0},
        {"id": 12, "customer_id": 2, "total": 80.0},
    ])
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        customers.to_excel(writer, sheet_name="customers", index=False)
        orders.to_excel(writer, sheet_name="orders", index=False)
    return buf.getvalue()


def _parquet_bytes() -> bytes:
    buf = io.BytesIO()
    pd.DataFrame([
        {"id": 1, "department": "Sales", "salary": 1000},
        {"id": 2, "department": "Sales", "salary": 1500},
        {"id": 3, "department": "Eng", "salary": 2000},
    ]).to_parquet(buf, index=False, engine="pyarrow")
    return buf.getvalue()


def _sqlite_bytes() -> bytes:
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)
    try:
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT)")
        conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL)")
        conn.executemany("INSERT INTO customers VALUES (?, ?)", [(1, "An"), (2, "Binh")])
        conn.executemany("INSERT INTO orders VALUES (?, ?, ?)", [(1, 1, 30.0), (2, 2, 70.0), (3, 2, 20.0)])
        conn.commit()
        conn.close()
        with open(path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(path):
            os.remove(path)


def _sql_bytes() -> bytes:
    return b"""
CREATE TABLE customers (id INTEGER, name TEXT);
INSERT INTO customers (id, name) VALUES (1, 'An'), (2, 'Binh');
CREATE TABLE orders (id INTEGER, customer_id INTEGER, total REAL);
INSERT INTO orders (id, customer_id, total) VALUES (1, 1, 25.0), (2, 1, 15.0), (3, 2, 100.0);
"""


TEST_CASES = [
    {
        "name": "csv",
        "filename": "sales.csv",
        "content": _csv_bytes,
        "queries": [
            ("easy", 'SELECT product, qty FROM sales ORDER BY id LIMIT 2', lambda rows: rows[0]["product"] == "A"),
            ("medium", 'SELECT product, SUM(qty * price) AS revenue FROM sales GROUP BY product ORDER BY revenue DESC', lambda rows: rows[0]["product"] == "A"),
            ("hard", "WITH totals AS (SELECT region, SUM(qty * price) AS revenue FROM sales GROUP BY region) SELECT region, CASE WHEN revenue > 50 THEN 'high' ELSE 'low' END AS tier FROM totals ORDER BY region", lambda rows: len(rows) == 3),
        ],
    },
    {
        "name": "json",
        "filename": "transactions.json",
        "content": _json_bytes,
        "queries": [
            ("easy", "SELECT COUNT(*) AS n FROM transactions", lambda rows: rows[0]["n"] == 3),
            ("medium", "SELECT category, SUM(amount) AS total FROM transactions GROUP BY category ORDER BY total DESC", lambda rows: rows[0]["category"] == "tech"),
        ],
    },
    {
        "name": "xlsx",
        "filename": "commerce.xlsx",
        "content": _xlsx_bytes,
        "queries": [
            ("easy", "SELECT COUNT(*) AS n FROM orders", lambda rows: rows[0]["n"] == 3),
            ("medium", "SELECT c.name, SUM(o.total) AS spend FROM orders o JOIN customers c ON o.customer_id = c.id GROUP BY c.name ORDER BY spend DESC", lambda rows: rows[0]["name"] == "An"),
            ("hard", "WITH ranked AS (SELECT c.city, o.total, ROW_NUMBER() OVER (PARTITION BY c.city ORDER BY o.total DESC) AS rn FROM orders o JOIN customers c ON o.customer_id = c.id) SELECT city, total FROM ranked WHERE rn = 1 ORDER BY total DESC", lambda rows: rows[0]["city"] == "HCM"),
        ],
    },
    {
        "name": "parquet",
        "filename": "staff.parquet",
        "content": _parquet_bytes,
        "queries": [
            ("easy", "SELECT department FROM staff ORDER BY id LIMIT 1", lambda rows: rows[0]["department"] == "Sales"),
            ("medium", "SELECT department, AVG(salary) AS avg_salary FROM staff GROUP BY department ORDER BY avg_salary DESC", lambda rows: rows[0]["department"] == "Eng"),
        ],
    },
    {
        "name": "sqlite",
        "filename": "shop.sqlite",
        "content": _sqlite_bytes,
        "queries": [
            ("easy", "SELECT COUNT(*) AS n FROM orders", lambda rows: rows[0]["n"] == 3),
            ("medium", "SELECT c.name, SUM(o.total) AS spend FROM orders o JOIN customers c ON o.customer_id = c.id GROUP BY c.name ORDER BY spend DESC", lambda rows: rows[0]["name"] == "Binh"),
        ],
    },
    {
        "name": "sql",
        "filename": "dump.sql",
        "content": _sql_bytes,
        "queries": [
            ("easy", "SELECT COUNT(*) AS n FROM customers", lambda rows: rows[0]["n"] == 2),
            ("medium", "SELECT c.name, SUM(o.total) AS spend FROM orders o JOIN customers c ON o.customer_id = c.id GROUP BY c.name ORDER BY spend DESC", lambda rows: rows[0]["name"] == "Binh"),
        ],
    },
]


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["name"] for c in TEST_CASES])
def test_uploaded_file_formats_query_from_easy_to_hard(case):
    conn_id = None
    try:
        conn_id, params, import_payload = _upload_dataset(case["filename"], case["content"]())
        assert params["db_type"] == "file"
        assert params.get("dataset_id")
        assert params.get("mdl_manifest", {}).get("models")
        assert len(import_payload["imported"]) >= 1

        for label, sql, check in case["queries"]:
            result = _query(params, sql)
            assert result["row_count"] > 0, f"{case['name']} {label} returned no rows"
            assert check(result["rows"]), f"{case['name']} {label} unexpected rows: {result['rows']}"
    finally:
        if conn_id:
            _cleanup(conn_id)
