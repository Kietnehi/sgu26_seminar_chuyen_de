"""Query execution service."""

import logging
import re
import time
from core.database import db_manager
from core.errors import map_query_error
from core.security import validate_sql
from core.active_connection import get_active_connection, invalidate as invalidate_conn_cache
from core.external_executor import execute_on_external, is_sql_type
from core.storage_executor import execute_on_storage
from domain.models import QueryResult
import base64
import json
try:
    from wren_core import SessionContext
except ImportError:
    SessionContext = None

logger = logging.getLogger(__name__)


class QueryService:
    """Service for validating and executing SQL queries."""

    def execute(self, sql: str, connection_params: dict | None = None) -> QueryResult:
        active = connection_params if connection_params else get_active_connection()
        
        # 1. Semantic Translation (skip for file/duckdb — those use storage/DuckDB execution, not a SQL server)
        db_type_active = active.get("db_type", "") if active else ""
        mdl_manifest = active.get("mdl_manifest") if active else None
        if mdl_manifest and SessionContext:
            try:
                # Format manifest for wren-core (Rust deserialization format expectations)
                if isinstance(mdl_manifest, str):
                    mdl_manifest = json.loads(mdl_manifest)
                
                formatted_manifest = _format_manifest_for_wren(mdl_manifest)
                manifest_json = json.dumps(formatted_manifest)
                mdl_base64 = base64.b64encode(manifest_json.encode('utf-8')).decode('utf-8')
                _WREN_TYPE_MAP = {"FILE": "DUCKDB", "SUPABASE": "POSTGRES"}
                db_type = active.get("db_type", "POSTGRES").upper()
                db_type = _WREN_TYPE_MAP.get(db_type, db_type)
                ctx = SessionContext(mdl_base64=mdl_base64, data_source=db_type)
                dialect_sql = ctx.transform_sql(sql)
                # MySQL doesn't support NULLS FIRST/LAST — strip them
                if db_type == "MYSQL":
                    dialect_sql = re.sub(r'\s+NULLS\s+(FIRST|LAST)', '', dialect_sql, flags=re.IGNORECASE)
                
                # Patch PostgreSQL date/time dialect bugs injected by wren_core Rust engine
                if "POSTGRES" in db_type:
                    dialect_sql = re.sub(r'\bcurrent_date\(\)', 'CURRENT_DATE', dialect_sql, flags=re.IGNORECASE)
                    dialect_sql = re.sub(r'\bcurrent_timestamp\(\)', 'CURRENT_TIMESTAMP', dialect_sql, flags=re.IGNORECASE)
                    dialect_sql = re.sub(r'\bINTERVAL\s+(\d+)\s+(\w+)\b', r"INTERVAL '\1 \2'", dialect_sql, flags=re.IGNORECASE)
                    
                logger.info(f"Translated Semantic SQL to {db_type} Dialect: {dialect_sql}")
                sql = dialect_sql
            except Exception as e:
                logger.warning(f"Semantic translation failed, falling back to direct SQL: {e}")


        # 2. Validation
        validation = validate_sql(sql)
        if not validation.is_valid:
            logger.warning(f"SQL validation failed: {validation.error_message}")
            return QueryResult(success=False, error=validation.error_message)

        safe_sql = validation.sanitized_sql

        if active and active.get("db_type") == "file":
            return self._exec_imported_scope(safe_sql, active)
        if active and is_sql_type(active.get("db_type", "")):
            return self._exec_external(safe_sql, active)

        return QueryResult(
            success=False,
            error="No active dataset selected. Please import or select a data source before running queries.",
        )

    def _exec_supabase(self, sql: str) -> QueryResult:
        try:
            start = time.perf_counter()
            result = db_manager.execute_query(sql)
            duration_ms = int((time.perf_counter() - start) * 1000)
            logger.info(f"Supabase query: {result['row_count']} rows")
            return QueryResult(
                columns=result["columns"],
                rows=result["rows"],
                row_count=result["row_count"],
                duration_ms=duration_ms,
                truncated=result.get("truncated", False),
                success=True,
            )
        except Exception as e:
            logger.exception("Supabase query error")
            return QueryResult(success=False, error=map_query_error(e))

    def _exec_external(self, sql: str, conn_row: dict) -> QueryResult:
        try:
            start = time.perf_counter()
            result = execute_on_external(conn_row, sql, db_manager._settings.QUERY_MAX_ROWS)
            duration_ms = int((time.perf_counter() - start) * 1000)
            logger.info(f"External({conn_row['db_type']}) query: {result['row_count']} rows")
            return QueryResult(
                columns=result["columns"],
                rows=result["rows"],
                row_count=result["row_count"],
                duration_ms=duration_ms,
                truncated=result.get("truncated", False),
                success=True,
            )
        except Exception as e:
            logger.exception("External query error")
            invalidate_conn_cache()
            return QueryResult(success=False, error=str(e))

    def _exec_imported_scope(self, sql: str, conn_row: dict) -> QueryResult:
        allowed_tables = {
            t.strip().lower()
            for t in (conn_row.get("database_name") or "").split(",")
            if t.strip()
        }
        if not allowed_tables:
            return QueryResult(success=False, error="Active imported dataset has no table scope.")

        referenced_tables = _extract_referenced_tables(sql)
        # Strip any schema prefix (e.g. "storage.table" → "table") before scope check
        referenced_bare = {t.split(".")[-1] for t in referenced_tables}
        out_of_scope = sorted(t for t in referenced_bare if t not in allowed_tables)
        if out_of_scope:
            return QueryResult(
                success=False,
                error=(
                    "Query references table(s) outside the active dataset: "
                    + ", ".join(out_of_scope)
                ),
            )

        # Try Storage-based execution (DuckDB on Parquet files)
        try:
            start = time.perf_counter()
            result = execute_on_storage(
                sql,
                allowed_tables,
                db_manager._settings.QUERY_MAX_ROWS,
                dataset_id=conn_row.get("dataset_id") or "",
            )
            duration_ms = int((time.perf_counter() - start) * 1000)
            return QueryResult(
                columns=result["columns"],
                rows=result["rows"],
                row_count=result["row_count"],
                duration_ms=duration_ms,
                truncated=result.get("truncated", False),
                success=True,
            )
        except ValueError:
            # No storage entries found → fall back to legacy PostgreSQL tables
            return self._exec_supabase(sql)
        except Exception as e:
            logger.error(f"Storage execution failed: {e}")
            return QueryResult(success=False, error=str(e))

    def health_check(self) -> bool:
        return db_manager.test_connection()

    @property
    def db(self):
        return db_manager


query_service = QueryService()


def _extract_referenced_tables(sql: str) -> set[str]:
    """Best-effort table scope extraction for SELECT queries."""
    clean_sql = re.sub(r"'[^']*'", "''", sql)
    cte_names = {
        m.group(1).lower()
        for m in re.finditer(r"(?:WITH|,)\s+\"?([a-zA-Z_][\w]*)\"?\s+AS\s*\(", clean_sql, re.IGNORECASE)
    }

    refs: set[str] = set()
    relation = r'(?:"?[a-zA-Z_][\w]*"?\.){0,2}"?[a-zA-Z_][\w]*"?'
    for match in re.finditer(
        rf"\b(?:FROM|JOIN)\s+(?!\()({relation})",
        clean_sql,
        re.IGNORECASE,
    ):
        _add_table_ref(refs, match.group(1), cte_names)
    return refs


def _add_table_ref(refs: set[str], raw_name: str, cte_names: set[str]) -> None:
    # Strip alias (e.g. "my_table AS t" → "my_table")
    raw_name = re.split(r"\s+(?:AS\s+)?\w", raw_name, maxsplit=1, flags=re.IGNORECASE)[0]
    parts = raw_name.replace('"', "").lower().split(".")
    # Only treat as schema-qualified if exactly 2 parts (schema.table), not column refs
    if len(parts) == 2 and parts[-2] in ("public", "main", "storage"):
        # Transparent schema prefixes — record just the bare table name
        table = parts[-1]
        if table not in cte_names:
            refs.add(table)
    elif len(parts) == 2:
        table = parts[-1]
        if table not in cte_names:
            refs.add(".".join(parts))
    elif len(parts) == 1:
        table = parts[0]
        if table not in cte_names:
            refs.add(table)
    # 3+ parts (e.g. catalog.schema.table) — take just table name
    elif len(parts) >= 3:
        table = parts[-1]
        if table not in cte_names:
            refs.add(table)


def _format_manifest_for_wren(manifest: dict) -> dict:
    """Format MDL manifest to match wren-core expectations without dropping semantic columns."""
    import copy
    manifest = copy.deepcopy(manifest)

    def convert_to_camel(snake_str):
        if snake_str in {"tableReference", "primaryKey", "joinType", "refSql"}:
            return snake_str
        components = snake_str.split('_')
        return components[0] + ''.join(x.title() for x in components[1:])

    def map_dict_keys(d):
        if isinstance(d, list):
            return [map_dict_keys(x) for x in d]
        if isinstance(d, dict):
            new_dict = {}
            for k, v in d.items():
                new_key = convert_to_camel(k)
                if k == "schema_name":
                    new_key = "schema"
                new_dict[new_key] = map_dict_keys(v)
            return new_dict
        return d

    camel_manifest = map_dict_keys(manifest)
    
    for m in camel_manifest.get("models", []):
        if "tableReference" in m and isinstance(m["tableReference"], str):
            ref = m["tableReference"]
            if "." in ref:
                parts = ref.split(".")
                if len(parts) == 3:
                    m["tableReference"] = {"catalog": parts[0], "schema": parts[1], "table": parts[2]}
                else:
                    m["tableReference"] = {"schema": parts[0], "table": parts[1]}
            else:
                m["tableReference"] = {"schema": "public", "table": ref}
                
    return camel_manifest
