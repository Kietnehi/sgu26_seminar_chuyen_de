"""Business logic for data import from multiple sources."""

import logging
from typing import List, Tuple
from urllib.parse import urlparse

import httpx

from adapters.base import BaseAdapter
from adapters.duckdb_adapter import DuckDBAdapter
from adapters.file_adapter import FileAdapter
from adapters.mongodb import MongoDBAdapter
from adapters.mysql import MySQLAdapter
from adapters.postgresql import PostgreSQLAdapter
from adapters.redis_adapter import RedisAdapter
from adapters.sqlite_adapter import SQLiteAdapter
from core.config import get_settings
from core.storage_writer import storage_writer
from schemas.import_schemas import ColumnInfo, DBType, ImportedTable, SourceInfo

logger = logging.getLogger(__name__)


def _build_adapter(
    db_type: DBType, host: str, port: int,
    database: str, username: str, password: str,
    connection_string: str = None,
) -> BaseAdapter:
    if db_type == DBType.postgresql:
        return PostgreSQLAdapter(host, port, database, username, password, connection_string)
    if db_type == DBType.mysql:
        return MySQLAdapter(host, port, database, username, password)
    if db_type == DBType.mongodb:
        return MongoDBAdapter(host, port, database, username, password, connection_string)
    if db_type == DBType.sqlite:
        return SQLiteAdapter(database)
    if db_type == DBType.duckdb:
        return DuckDBAdapter(database)
    if db_type == DBType.redis:
        return RedisAdapter(host, port, database, username, password)
    raise ValueError(f"Unsupported db_type: {db_type}")


def _to_source_info(sources) -> List[SourceInfo]:
    return [
        SourceInfo(
            name=s.name,
            estimated_rows=s.estimated_rows,
            columns=[ColumnInfo(name=c.name, type=c.type) for c in s.columns],
        )
        for s in sources
    ]


def _notify_schema_refresh():
    """Tell nl2sql-service to invalidate its schema cache."""
    try:
        url = f"{get_settings().NL2SQL_SERVICE_URL}/schema/refresh"
        httpx.post(url, timeout=3.0)
        logger.info("Schema cache refresh notified")
    except Exception as e:
        logger.warning(f"Could not notify schema refresh: {e}")


def _source_key(db_type, host: str, port: int, database: str, connection_string: str = None) -> str:
    """Build a stable, credential-free key for one upstream database."""
    resolved_host = host or ""
    resolved_port = port or ""
    resolved_database = database or ""

    if connection_string:
        try:
            parsed = urlparse(connection_string)
            resolved_host = parsed.hostname or resolved_host
            resolved_port = parsed.port or resolved_port
            resolved_database = (parsed.path or "").lstrip("/").split("?")[0] or resolved_database
        except Exception:
            pass

    db_type_value = getattr(db_type, "value", str(db_type))
    return f"{db_type_value}:{resolved_host}:{resolved_port}:{resolved_database}"


class ImportService:
    def __init__(self):
        self._last_file_dataset: dict | None = None

    def test_connection(
        self, db_type, host, port, database, username, password, connection_string=None
    ) -> Tuple[bool, str]:
        adapter = _build_adapter(db_type, host, port, database, username, password, connection_string)
        try:
            ok = adapter.test_connection()
            return ok, "Connection successful" if ok else "Connection failed"
        except Exception as e:
            return False, str(e)
        finally:
            adapter.close()

    def list_sources(
        self, db_type, host, port, database, username, password, connection_string=None
    ) -> Tuple[bool, List[SourceInfo], str]:
        adapter = _build_adapter(db_type, host, port, database, username, password, connection_string)
        try:
            sources = adapter.list_sources()
            return True, _to_source_info(sources), ""
        except Exception as e:
            logger.error(f"list_sources error: {e}")
            return False, [], str(e)
        finally:
            adapter.close()

    def execute_import(
        self, db_type, host, port, database, username, password,
        tables: List[str], limit: int = 10000, connection_string=None,
    ) -> Tuple[List[ImportedTable], List[str]]:
        """Register source DB tables only. No data is copied into Supabase Postgres."""
        adapter = _build_adapter(db_type, host, port, database, username, password, connection_string)
        imported: List[ImportedTable] = []
        errors: List[str] = []
        try:
            all_sources = {s.name: s for s in adapter.list_sources()}
            for table in tables:
                try:
                    src = all_sources.get(table)
                    estimated_rows = (src.estimated_rows or 0) if src else 0
                    imported.append(ImportedTable(
                        source=table,
                        destination_table=table,
                        rows_imported=estimated_rows,
                    ))
                except Exception as e:
                    errors.append(f"{table}: {e}")
                    logger.error(f"Import error for table '{table}': {e}")
        finally:
            adapter.close()
        if imported:
            _notify_schema_refresh()
        return imported, errors

    def list_file_sources(self, file_content: bytes, filename: str) -> List[SourceInfo]:
        adapter = FileAdapter(file_content, filename)
        return _to_source_info(adapter.list_sources())

    def import_file(
        self, file_content: bytes, filename: str,
        tables: List[str], limit: int = 10000,
        user_id: str = "public",
    ) -> Tuple[List[ImportedTable], List[str]]:
        """Store raw file + Parquet tables in Storage and metadata in fixed Postgres tables."""
        import pandas as pd

        self._last_file_dataset = None
        adapter = FileAdapter(file_content, filename)
        sources_to_import = tables if tables else [s.name for s in adapter.list_sources()]
        table_frames = {}
        errors: List[str] = []

        for source in sources_to_import:
            try:
                data = adapter.read_data(source, limit)
                table_frames[source] = (
                    pd.DataFrame(data["rows"], columns=data["columns"])
                    if data["rows"]
                    else pd.DataFrame(columns=data["columns"])
                )
            except Exception as e:
                errors.append(f"{source}: {e}")
                logger.error(f"File import error for '{source}': {e}")

        if not table_frames:
            return [], errors or ["No tables found in uploaded file."]

        source_format = filename.rsplit(".", 1)[-1].lower() if "." in filename else "unknown"
        try:
            dataset = storage_writer.create_file_dataset(
                file_bytes=file_content,
                original_filename=filename,
                source_format=source_format,
                tables=table_frames,
                user_id=user_id,
            )
            self._last_file_dataset = dataset
            _notify_schema_refresh()
            return [
                ImportedTable(
                    source=t["source_table_name"],
                    destination_table=t["logical_name"],
                    rows_imported=t["row_count"],
                )
                for t in dataset["tables"]
            ], errors
        except Exception as e:
            logger.error(f"File dataset upload error for '{filename}': {e}")
            return [], errors + [str(e)]

    def consume_last_file_dataset(self) -> dict | None:
        dataset = self._last_file_dataset
        self._last_file_dataset = None
        return dataset


import_service = ImportService()
