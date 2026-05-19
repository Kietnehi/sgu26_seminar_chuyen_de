"""Execute SQL in DuckDB over Parquet files stored in Supabase Storage."""

import logging
from typing import List

import duckdb
import httpx
import psycopg2
import psycopg2.extras

from core.config import get_settings

logger = logging.getLogger(__name__)


def _get_dataset_entries(dataset_id: str, logical_names: List[str]) -> dict:
    s = get_settings()
    if not dataset_id:
        return {}
    conn = psycopg2.connect(s.database_url)
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT logical_name, parquet_storage_path, columns, row_count
                FROM public.dataset_tables
                WHERE dataset_id = %s
                  AND logical_name = ANY(%s)
                """,
                (dataset_id, logical_names),
            )
            return {r["logical_name"]: dict(r) for r in cur.fetchall()}
    finally:
        conn.close()


def _get_legacy_storage_entries(logical_names: List[str]) -> dict:
    """Compatibility for older rows if storage_registry still exists."""
    s = get_settings()
    conn = psycopg2.connect(s.database_url)
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT to_regclass('public.storage_registry') IS NOT NULL AS exists
                """
            )
            if not cur.fetchone()["exists"]:
                return {}
            cur.execute(
                "SELECT * FROM public.storage_registry WHERE logical_name = ANY(%s)",
                (logical_names,),
            )
            return {r["logical_name"]: dict(r) for r in cur.fetchall()}
    finally:
        conn.close()


def _get_signed_url(storage_path: str) -> str:
    s = get_settings()
    resp = httpx.post(
        f"{s.SUPABASE_URL}/storage/v1/object/sign/{s.SUPABASE_BUCKET}/{storage_path}",
        json={"expiresIn": 3600},
        headers={
            "Authorization": f"Bearer {s.SUPABASE_SERVICE_ROLE_KEY}",
            "Content-Type": "application/json",
        },
        timeout=10.0,
    )
    resp.raise_for_status()
    signed = resp.json().get("signedURL", "")
    if not signed.startswith("http"):
        if signed.startswith("/object/"):
            signed = "/storage/v1" + signed
        return f"{s.SUPABASE_URL}{signed}"
    return signed


def _make_duckdb_conn() -> duckdb.DuckDBPyConnection:
    conn = duckdb.connect(":memory:")
    try:
        conn.execute("LOAD httpfs")
    except Exception:
        conn.execute("INSTALL httpfs; LOAD httpfs")
    return conn


def _sql_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def execute_on_storage(
    sql: str,
    allowed_tables: set,
    max_rows: int = 1000,
    dataset_id: str = "",
) -> dict:
    """
    Create DuckDB in-memory views backed by Supabase Storage Parquet files.

    This never creates data tables in Supabase Postgres.
    """
    logical_names = sorted(allowed_tables)
    entries = _get_dataset_entries(dataset_id, logical_names) if dataset_id else {}
    if not entries:
        entries = _get_legacy_storage_entries(logical_names)

    if not entries:
        raise ValueError(
            "No storage data found for the active dataset. "
            "The file may have been deleted or not yet uploaded."
        )

    conn = _make_duckdb_conn()
    try:
        for name, entry in entries.items():
            storage_path = entry.get("parquet_storage_path") or entry.get("storage_path")
            if not storage_path:
                continue
            signed_url = _get_signed_url(storage_path)
            if storage_path.endswith(".csv"):
                reader = f"read_csv_auto({_sql_literal(signed_url)})"
            elif storage_path.endswith(".json"):
                reader = f"read_json_auto({_sql_literal(signed_url)})"
            else:
                reader = f"read_parquet({_sql_literal(signed_url)})"
            conn.execute(f'CREATE VIEW "{name}" AS SELECT * FROM {reader}')
            logger.info("DuckDB view %s -> %s", name, storage_path)

        import re
        clean_sql = re.sub(
            r'\b(?:memory|storage)\."?main"?\."?([a-zA-Z_]\w*)"?',
            r'"\1"',
            sql,
            flags=re.IGNORECASE,
        )
        clean_sql = re.sub(r'\b(?:memory|storage|main)\."?([a-zA-Z_]\w*)"?', r'"\1"', clean_sql, flags=re.IGNORECASE)
        rel = conn.execute(clean_sql)
        columns = [d[0] for d in rel.description] if rel.description else []
        rows_raw = rel.fetchmany(max_rows + 1)
        truncated = len(rows_raw) > max_rows
        rows = [dict(zip(columns, r)) for r in rows_raw[:max_rows]]

        return {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "truncated": truncated,
        }
    finally:
        conn.close()
