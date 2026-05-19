"""Write imported data into Supabase PostgreSQL."""

import re
import logging
import hashlib
import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from typing import List, Dict, Any, Optional
from core.config import get_settings

logger = logging.getLogger(__name__)


def _safe_name(name: str) -> str:
    """Convert any string to a safe PostgreSQL identifier (max 63 chars)."""
    name = str(name)
    name = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    if not name or name[0].isdigit():
        name = "col_" + name
    return name[:63].lower()


def _stable_suffix(*parts: str) -> str:
    key = "|".join(str(part or "") for part in parts)
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]


def _import_table_name(source_name: str, source_type: str = "", source_key: str = "") -> str:
    """Return a stable, safe table name for one imported dataset."""
    suffix = _stable_suffix(source_type, source_key, source_name)
    prefix = f"imported_{_safe_name(source_name)}"
    max_prefix_len = 63 - len(suffix) - 1
    return f"{prefix[:max_prefix_len]}_{suffix}"


def _pg_type(python_type: str) -> str:
    mapping = {
        "int64": "BIGINT",
        "int32": "INTEGER",
        "int": "BIGINT",
        "float64": "DOUBLE PRECISION",
        "float32": "REAL",
        "float": "DOUBLE PRECISION",
        "bool": "BOOLEAN",
        "object": "TEXT",
        "str": "TEXT",
        "NoneType": "TEXT",
        "datetime64": "TIMESTAMP",
    }
    for k, v in mapping.items():
        if k in python_type:
            return v
    return "TEXT"


def _serialize(value: Any) -> Any:
    """Make value safe for psycopg2 insertion."""
    if value is None:
        return None
    if isinstance(value, (int, float, bool)):
        return value
    if isinstance(value, str):
        return value
    return str(value)


class SupabaseWriter:
    def __init__(self):
        self._settings = get_settings()

    @contextmanager
    def _get_conn(self):
        """Open a DB connection and guarantee it is closed on exit."""
        conn = psycopg2.connect(self._settings.database_url)
        try:
            yield conn
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def ensure_registry_table(self):
        """Legacy table-import path is disabled; file data lives in Storage."""
        raise RuntimeError("Legacy Supabase table import is disabled. Use StorageWriter datasets instead.")

    def list_registry(self) -> list[dict]:
        """Return all rows from import_registry ordered by most recent."""
        try:
            with self._get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT source_type, source_name, destination_table, row_count, imported_at
                        FROM public.import_registry
                        ORDER BY imported_at DESC
                    """)
                    cols = [d[0] for d in cur.description]
                    rows = cur.fetchall()
                    return [dict(zip(cols, r)) for r in rows]
        except Exception:
            return []

    def import_data(
        self,
        source_name: str,
        source_type: str,
        columns: List[str],
        rows: List[Dict[str, Any]],
        col_types: Optional[Dict[str, str]] = None,
        source_key: str = "",
    ) -> str:
        """
        Create/replace table in Supabase and insert data.
        Returns destination table name.
        """
        raise RuntimeError("Legacy Supabase table import is disabled. Use StorageWriter datasets instead.")


writer = SupabaseWriter()
