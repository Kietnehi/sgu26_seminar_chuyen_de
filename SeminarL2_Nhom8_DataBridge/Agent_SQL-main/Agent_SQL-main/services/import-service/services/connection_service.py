"""Manage saved database connections stored in a local SQLite database."""

import json
import logging
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import List, Optional, Tuple

from core.config import get_settings
from adapters.postgresql import PostgreSQLAdapter
from adapters.mysql import MySQLAdapter
from adapters.mongodb import MongoDBAdapter
from adapters.sqlite_adapter import SQLiteAdapter
from adapters.redis_adapter import RedisAdapter
from adapters.duckdb_adapter import DuckDBAdapter
from adapters.base import BaseAdapter
from schemas.connection_schemas import SavedConnection
from urllib.parse import urlparse, unquote

logger = logging.getLogger(__name__)

_SQL_TYPES = {"postgresql", "mysql", "sqlite", "duckdb", "file"}


class RowWrapper(dict):
    def __init__(self, d):
        super().__init__(d)
        self._values = list(d.values())

    def __getitem__(self, item):
        if isinstance(item, int):
            return self._values[item]
        return super().__getitem__(item)


class PostgresCursorWrapper:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, sql: str, params: tuple = ()):
        # Translate table names to app_private Postgres schema
        sql = sql.replace("saved_connections", "app_private.connections")
        sql = sql.replace("connection_members", "app_private.connection_members")
        sql = sql.replace("user_active_connections", "app_private.user_active_connections")
        sql = sql.replace("import_registry", "app_private.import_registry")
        
        # Translate placeholders (? -> %s)
        sql = sql.replace("?", "%s")
        
        # Translate SQLite datetime functions
        sql = sql.replace("datetime('now')", "now()")
        
        self.cursor.execute(sql, params)
        return self

    def fetchone(self):
        row = self.cursor.fetchone()
        return RowWrapper(row) if row else None

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [RowWrapper(row) for row in rows]

    @property
    def rowcount(self):
        return self.cursor.rowcount


@contextmanager
def _open_db():
    import psycopg2
    import psycopg2.extras
    settings = get_settings()
    conn = psycopg2.connect(
        host=settings.SUPABASE_DB_HOST,
        port=settings.SUPABASE_DB_PORT,
        dbname=settings.SUPABASE_DB_NAME,
        user=settings.SUPABASE_DB_USER,
        password=settings.SUPABASE_DB_PASSWORD,
        connect_timeout=10,
    )
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        yield PostgresCursorWrapper(cursor)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class _StorageRegistryAdapter(BaseAdapter):
    """Adapter for file sources stored in Supabase Storage (Parquet)."""

    def __init__(self, entries: dict, tables: set):
        self._entries = entries
        self._tables = tables

    def test_connection(self) -> bool:
        return bool(self._entries)

    def list_sources(self):
        from adapters.base import ColumnDef, SourceMeta
        result = []
        for name, entry in self._entries.items():
            cols = [ColumnDef(name=c["name"], type=c["type"]) for c in (entry.get("columns") or [])]
            result.append(SourceMeta(name=name, columns=cols, estimated_rows=entry.get("row_count", 0)))
        return result

    def read_data(self, source: str, limit: int = 100) -> dict:
        import io
        import pandas as pd
        from core.storage_writer import storage_writer
        entry = self._entries.get(source)
        if not entry:
            return {"columns": [], "rows": []}
        storage_path = entry.get("parquet_storage_path") or entry.get("storage_path")
        raw = storage_writer.download_file(storage_path)
        df = pd.read_parquet(io.BytesIO(raw)).head(limit)
        df = df.where(pd.notna(df), None)
        return {"columns": list(df.columns), "rows": df.to_dict(orient="records")}

    def generate_mdl(self) -> dict:
        models = []
        for name, entry in self._entries.items():
            cols = [
                {"name": c["name"], "type": c["type"], "isCalculated": False}
                for c in (entry.get("columns") or [])
            ]
            models.append({
                "name": name,
                "tableReference": {"catalog": "memory", "schema": "main", "table": name},
                "columns": cols,
                "primaryKey": entry.get("primary_key") or "",
            })
        return {"catalog": "wren", "schema": "main", "models": models,
                "relationships": []}

    def close(self):
        pass


def parse_connection_string(connection_string: str) -> dict:
    """Parse connection string to retrieve host, port, database, user, password."""
    if not connection_string:
        return {}
    try:
        parsed = urlparse(connection_string)
        username = unquote(parsed.username) if parsed.username else None
        password = unquote(parsed.password) if parsed.password else None
        host = parsed.hostname or "localhost"
        port = parsed.port
        database_name = parsed.path.lstrip("/") if parsed.path else ""
        if "?" in database_name:
            database_name = database_name.split("?")[0]
        return {
            "host": host,
            "port": port,
            "database_name": database_name,
            "username": username,
            "password": password,
        }
    except Exception:
        return {}


class ConnectionService:

    def ensure_table(self):
        pass


    # ── CRUD ─────────────────────────────────────────────────────────────────

    def find_by_params(
        self, user_id: str, db_type: str, host: Optional[str], port: Optional[int], database_name: str
    ) -> Optional[SavedConnection]:
        """Return existing connection with same db_type/host/port/database for this user, or None."""
        self.ensure_table()
        with _open_db() as db:
            cur = db.execute("""
                SELECT id,name,db_type,host,port,database_name,username,is_active,created_at,last_used_at,connection_string,dataset_id
                FROM saved_connections
                WHERE user_id=? AND db_type=? AND coalesce(host,'')=? AND coalesce(database_name,'')=?
                  AND (port=? OR (port IS NULL AND ? IS NULL))
                LIMIT 1
            """, (user_id, db_type, host or '', database_name or '', port, port))
            row = cur.fetchone()
            return self._to_model(dict(row)) if row else None

    def create_file_source(
        self, user_id: str, filename: str, destination_tables: List[str],
        connection_string: Optional[str] = None,
        dataset_id: Optional[str] = None,
        mdl_manifest: Optional[dict] = None,
    ) -> SavedConnection:
        """Create a single 'file' connection scoped to the tables from one import."""
        self.ensure_table()
        table_scope = ",".join(destination_tables)
        return self.create(
            user_id=user_id,
            name=filename,
            db_type='file',
            host='',
            port=None,
            database_name=table_scope,
            username=None,
            password=None,
            connection_string=connection_string,
            dataset_id=dataset_id,
            mdl_manifest=mdl_manifest,
        )

    def _find_by_name_and_type(self, user_id: str, name: str, db_type: str) -> Optional[SavedConnection]:
        with _open_db() as db:
            cur = db.execute("""
                SELECT id,name,db_type,host,port,database_name,username,is_active,created_at,last_used_at,connection_string,dataset_id
                FROM saved_connections
                WHERE user_id=? AND db_type=? AND name=?
                LIMIT 1
            """, (user_id, db_type, name))
            row = cur.fetchone()
            return self._to_model(dict(row)) if row else None

    def create(
        self, user_id: str, name: str, db_type: str, host: Optional[str], port: Optional[int],
        database_name: str, username: Optional[str], password: Optional[str],
        connection_string: Optional[str] = None,
        dataset_id: Optional[str] = None,
        mdl_manifest: Optional[dict] = None,
    ) -> SavedConnection:
        self.ensure_table()

        if connection_string:
            parsed = parse_connection_string(connection_string)
            if not host: host = parsed.get("host")
            if not port: port = parsed.get("port")
            if not database_name: database_name = parsed.get("database_name") or ""
            if not username: username = parsed.get("username")
            if not password: password = parsed.get("password")

        conn_id = str(uuid.uuid4())

        if mdl_manifest is None:
            try:
                adapter = self._make_adapter({
                    "db_type": db_type, "host": host, "port": port,
                    "database_name": database_name, "username": username, "password": password,
                    "connection_string": connection_string, "dataset_id": dataset_id,
                })
                if hasattr(adapter, 'generate_mdl'):
                    mdl_manifest = adapter.generate_mdl()
            except Exception as e:
                logger.error(f"Failed to generate MDL Manifest: {e}")
            finally:
                if 'adapter' in locals() and hasattr(adapter, 'close'):
                    adapter.close()

        mdl_json = json.dumps(mdl_manifest) if mdl_manifest else None

        with _open_db() as db:
            db.execute("""
                INSERT INTO saved_connections
                    (id, user_id, name, db_type, host, port, database_name, username, password, connection_string, dataset_id, mdl_manifest)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, (conn_id, user_id, name, db_type, host, port, database_name or "", username, password, connection_string, dataset_id, mdl_json))
            cur = db.execute(
                "SELECT id,name,db_type,host,port,database_name,username,is_active,created_at,connection_string,dataset_id FROM saved_connections WHERE id=?",
                (conn_id,)
            )
            row = cur.fetchone()
        return self._to_model(dict(row))

    def get_by_id(self, conn_id: str, user_id: str, email: Optional[str] = None) -> Optional[SavedConnection]:
        self.ensure_table()
        with _open_db() as db:
            if email:
                cur = db.execute("""
                    SELECT id, name, db_type, host, port, database_name, username, created_at, last_used_at, connection_string, dataset_id,
                           CASE WHEN user_id=? THEN 'admin' ELSE (SELECT role FROM connection_members WHERE connection_id=saved_connections.id AND email=?) END as role
                    FROM saved_connections
                    WHERE id=? AND (user_id=? OR id IN (SELECT connection_id FROM connection_members WHERE email=?))
                """, (user_id, email, conn_id, user_id, email))
            else:
                cur = db.execute("""
                    SELECT id, name, db_type, host, port, database_name, username, created_at, last_used_at, connection_string, dataset_id, 'admin' as role
                    FROM saved_connections
                    WHERE id=? AND user_id=?
                """, (conn_id, user_id))
            row = cur.fetchone()
            if row:
                d = dict(row)
                conn = self._to_model(d)
                conn.role = d.get("role", "viewer")
                return conn
            return None

    def get_by_id_raw(self, conn_id: str, user_id: str, email: Optional[str] = None) -> Optional[dict]:
        """Return full row including mdl_manifest (for internal/gateway use only)."""
        try:
            self.ensure_table()
            with _open_db() as db:
                if email:
                    cur = db.execute("""
                        SELECT *,
                               CASE WHEN user_id=? THEN 'admin' ELSE (SELECT role FROM connection_members WHERE connection_id=saved_connections.id AND email=?) END as role
                        FROM saved_connections
                        WHERE id=? AND (user_id=? OR id IN (SELECT connection_id FROM connection_members WHERE email=?))
                    """, (user_id, email, conn_id, user_id, email))
                else:
                    cur = db.execute("""
                        SELECT *, 'admin' as role
                        FROM saved_connections
                        WHERE id=? AND user_id=?
                    """, (conn_id, user_id))
                row = cur.fetchone()
            return self._parse_raw(dict(row)) if row else None
        except Exception as e:
            logger.error(f"get_by_id_raw: {e}")
            return None

    def list_all(self, user_id: str, email: Optional[str] = None) -> List[SavedConnection]:
        self.ensure_table()
        with _open_db() as db:
            cur_act = db.execute("SELECT connection_id FROM user_active_connections WHERE user_id = ?", (user_id,))
            act_row = cur_act.fetchone()
            active_id = act_row[0] if act_row else None

            if email:
                cur = db.execute("""
                    SELECT id, name, db_type, host, port, database_name, username,
                           created_at, last_used_at, connection_string, dataset_id,
                           CASE WHEN user_id=? THEN 'admin' ELSE (SELECT role FROM connection_members WHERE connection_id=saved_connections.id AND email=?) END as role
                    FROM saved_connections
                    WHERE user_id=? OR id IN (SELECT connection_id FROM connection_members WHERE email=?)
                    ORDER BY created_at DESC
                """, (user_id, email, user_id, email))
            else:
                cur = db.execute("""
                    SELECT id, name, db_type, host, port, database_name, username,
                           created_at, last_used_at, connection_string, dataset_id,
                           'admin' as role
                    FROM saved_connections
                    WHERE user_id=?
                    ORDER BY created_at DESC
                """, (user_id,))

            results = []
            for r in cur.fetchall():
                d = dict(r)
                conn = self._to_model(d)
                conn.is_active = (conn.id == active_id)
                conn.role = d.get("role", "viewer")
                results.append(conn)
            return results

    def delete(self, conn_id: str, user_id: str) -> bool:
        from core.storage_writer import storage_writer
        with _open_db() as db:
            cur = db.execute(
                "SELECT db_type, database_name, dataset_id FROM saved_connections WHERE id=? AND user_id=?",
                (conn_id, user_id),
            )
            row = cur.fetchone()
            row_data = dict(row) if row else None

            del_cur = db.execute(
                "DELETE FROM saved_connections WHERE id=? AND user_id=?",
                (conn_id, user_id),
            )
            ok = del_cur.rowcount > 0

            # Delete members and active connections associated with it
            db.execute("DELETE FROM connection_members WHERE connection_id=?", (conn_id,))
            db.execute("DELETE FROM user_active_connections WHERE connection_id=?", (conn_id,))

            if ok and row_data and row_data.get("db_type") == "file":
                if row_data.get("dataset_id"):
                    storage_writer.delete_dataset(row_data["dataset_id"])
                    return ok
                table_names = [t.strip() for t in (row_data.get("database_name") or "").split(",") if t.strip()]
                for table_name in table_names:
                    storage_writer.delete_logical_table(table_name)
                    db.execute(
                        "DELETE FROM import_registry WHERE destination_table=?",
                        (table_name,),
                    )
        return ok

    # ── Activation ───────────────────────────────────────────────────────────

    def activate(self, conn_id: str, user_id: str, email: Optional[str] = None) -> bool:
        conn_info = self.get_by_id(conn_id, user_id, email)
        if not conn_info:
            return False

        with _open_db() as db:
            db.execute("""
                INSERT INTO user_active_connections (user_id, connection_id)
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET connection_id = EXCLUDED.connection_id, activated_at = datetime('now')
            """, (user_id, conn_id))
            db.execute("UPDATE saved_connections SET last_used_at=datetime('now') WHERE id=?", (conn_id,))
        return True

    def deactivate_all(self, user_id: str):
        with _open_db() as db:
            db.execute("DELETE FROM user_active_connections WHERE user_id = ?", (user_id,))

    def get_active_raw(self, user_id: str, email: Optional[str] = None) -> Optional[dict]:
        """Return full row including password and mdl_manifest (internal use only)."""
        try:
            self.ensure_table()
            with _open_db() as db:
                cur = db.execute("SELECT connection_id FROM user_active_connections WHERE user_id = ?", (user_id,))
                row = cur.fetchone()
                if not row:
                    if email:
                        cur = db.execute("""
                            SELECT * FROM saved_connections
                            WHERE user_id = ? OR id IN (SELECT connection_id FROM connection_members WHERE email = ?)
                            ORDER BY last_used_at DESC, created_at DESC LIMIT 1
                        """, (user_id, email))
                    else:
                        cur = db.execute("""
                            SELECT * FROM saved_connections
                            WHERE user_id = ?
                            ORDER BY last_used_at DESC, created_at DESC LIMIT 1
                        """, (user_id,))
                    conn_row = cur.fetchone()
                    return self._parse_raw(dict(conn_row)) if conn_row else None

                conn_id = row[0]
                return self.get_by_id_raw(conn_id, user_id, email)
        except Exception as e:
            logger.error(f"get_active_raw: {e}")
            return None

    def get_any_active_raw(self) -> Optional[dict]:
        """Return the active connection for any user (internal use by query-service)."""
        try:
            self.ensure_table()
            with _open_db() as db:
                cur = db.execute(
                    "SELECT * FROM saved_connections ORDER BY last_used_at DESC, created_at DESC LIMIT 1"
                )
                row = cur.fetchone()
            return self._parse_raw(dict(row)) if row else None
        except Exception as e:
            logger.error(f"get_any_active_raw: {e}")
            return None

    def get_active(self, user_id: str, email: Optional[str] = None) -> Optional[SavedConnection]:
        row = self.get_active_raw(user_id, email)
        if row:
            conn = self._to_model(row)
            conn.role = row.get("role", "viewer")
            return conn
        return None

    # ── Test ─────────────────────────────────────────────────────────────────

    def test_by_id(self, conn_id: str, user_id: str, email: Optional[str] = None) -> Tuple[bool, str]:
        self.ensure_table()
        row = self.get_by_id_raw(conn_id, user_id, email)
        if not row:
            return False, "Connection not found"
        return self._test_row(row)

    def test_params(
        self, db_type: str, host: Optional[str], port: Optional[int],
        database_name: str, username: Optional[str], password: Optional[str],
        connection_string: Optional[str] = None,
    ) -> Tuple[bool, str]:
        if connection_string:
            parsed = parse_connection_string(connection_string)
            if not host: host = parsed.get("host")
            if not port: port = parsed.get("port")
            if not database_name: database_name = parsed.get("database_name") or ""
            if not username: username = parsed.get("username")
            if not password: password = parsed.get("password")

        return self._test_row({
            "db_type": db_type, "host": host, "port": port,
            "database_name": database_name, "username": username, "password": password,
            "connection_string": connection_string,
        })

    # ── Schema ───────────────────────────────────────────────────────────────

    def get_active_schema(self, user_id: str, email: Optional[str] = None) -> Tuple[str, Optional[SavedConnection], Optional[List[dict]]]:
        """Return (schema_string, active_connection, raw_schema) for the currently active DB."""
        active_raw = self.get_active_raw(user_id, email)
        if not active_raw:
            return "", None, None
        active = self._to_model(active_raw)
        active.role = active_raw.get("role", "viewer")
        adapter = self._make_adapter(active_raw)
        try:
            sources = adapter.list_sources()
            raw_sources = [
                {
                    "name": s.name,
                    "estimated_rows": s.estimated_rows,
                    "columns": [{"name": c.name, "type": c.type} for c in s.columns]
                }
                for s in sources
            ]
            lines = [f"## Database Schema ({active.db_type}) — {active.name}\n"]
            for src in sources:
                lines.append(f"\n### Table: {src.name}")
                lines.append("| Column | Type |")
                lines.append("|--------|------|")
                for col in src.columns:
                    lines.append(f"| {col.name} | {col.type} |")
            schema_string = "\n".join(lines) if active.db_type in _SQL_TYPES else ""
            return schema_string, active, raw_sources
        except Exception as e:
            logger.error(f"get_active_schema: {e}")
            return "", active, None
        finally:
            adapter.close()

    def preview_table_data(self, user_id: str, table_name: str, limit: int = 10, email: Optional[str] = None) -> dict:
        active = self.get_active(user_id, email)
        if not active:
            raise Exception("No active database connection.")
        active_raw = self.get_active_raw(user_id, email)
        adapter = self._make_adapter(active_raw)
        try:
            return adapter.read_data(table_name, limit)
        finally:
            adapter.close()

    # ── Supabase Auth & Member Sharing Helpers ─────────────────────────────────

    def _resolve_email_from_uid(self, user_id: str) -> Optional[str]:
        """Query Supabase Postgres to resolve user_id to email."""
        import psycopg2
        settings = get_settings()
        try:
            conn = psycopg2.connect(
                host=settings.SUPABASE_DB_HOST,
                port=settings.SUPABASE_DB_PORT,
                dbname=settings.SUPABASE_DB_NAME,
                user=settings.SUPABASE_DB_USER,
                password=settings.SUPABASE_DB_PASSWORD,
                connect_timeout=5,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT email FROM auth.users WHERE id = %s", (user_id,))
                row = cur.fetchone()
                return row[0] if row else None
        except Exception as e:
            logger.error(f"Failed to resolve email from uid {user_id}: {e}")
            return None
        finally:
            if 'conn' in locals() and conn:
                conn.close()

    def add_member(self, conn_id: str, admin_id: str, target_email: str, role: str = "viewer") -> bool:
        self.ensure_table()
        with _open_db() as db:
            cur = db.execute("SELECT user_id FROM saved_connections WHERE id = ?", (conn_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Connection not found")
            owner_id = row[0]
        
        is_admin = (owner_id == admin_id)
        if not is_admin:
            admin_email = self._resolve_email_from_uid(admin_id)
            if not admin_email:
                raise PermissionError("Only connection admins can add members")
            with _open_db() as db:
                cur = db.execute(
                    "SELECT role FROM connection_members WHERE connection_id = ? AND email = ?",
                    (conn_id, admin_email)
                )
                member_row = cur.fetchone()
                if not member_row or member_row[0] != 'admin':
                    raise PermissionError("Only connection admins can add members")
        
        with _open_db() as db:
            db.execute("""
                INSERT INTO connection_members (connection_id, email, role, granted_by)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(connection_id, email) DO UPDATE SET role = EXCLUDED.role
            """, (conn_id, target_email, role, admin_id))
        return True

    def get_members(self, conn_id: str, admin_id: str) -> List[dict]:
        self.ensure_table()
        with _open_db() as db:
            cur = db.execute("SELECT user_id FROM saved_connections WHERE id = ?", (conn_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Connection not found")
            owner_id = row[0]
        
        is_admin = (owner_id == admin_id)
        if not is_admin:
            admin_email = self._resolve_email_from_uid(admin_id)
            if not admin_email:
                raise PermissionError("Only connection admins can view members")
            with _open_db() as db:
                cur = db.execute(
                    "SELECT role FROM connection_members WHERE connection_id = ? AND email = ?",
                    (conn_id, admin_email)
                )
                member_row = cur.fetchone()
                if not member_row or member_row[0] != 'admin':
                    raise PermissionError("Only connection admins can view members")
        
        with _open_db() as db:
            cur = db.execute("""
                SELECT email, role, created_at as granted_at
                FROM connection_members
                WHERE connection_id = ?
                ORDER BY created_at DESC
            """, (conn_id,))
            rows = [dict(r) for r in cur.fetchall()]
        
        owner_email = self._resolve_email_from_uid(owner_id) or f"user_{owner_id[:8]}"
        owner_member = {
            "email": owner_email,
            "role": "admin",
            "granted_at": "Original Owner"
        }
        rows = [r for r in rows if r["email"] != owner_email]
        return [owner_member] + rows

    def remove_member(self, conn_id: str, admin_id: str, target_email: str) -> bool:
        self.ensure_table()
        with _open_db() as db:
            cur = db.execute("SELECT user_id FROM saved_connections WHERE id = ?", (conn_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Connection not found")
            owner_id = row[0]
        
        owner_email = self._resolve_email_from_uid(owner_id)
        if owner_email and target_email == owner_email:
            raise PermissionError("Cannot remove the original owner of the connection")
            
        is_admin = (owner_id == admin_id)
        if not is_admin:
            admin_email = self._resolve_email_from_uid(admin_id)
            if not admin_email:
                raise PermissionError("Only connection admins can remove members")
            with _open_db() as db:
                cur = db.execute(
                    "SELECT role FROM connection_members WHERE connection_id = ? AND email = ?",
                    (conn_id, admin_email)
                )
                member_row = cur.fetchone()
                if not member_row or member_row[0] != 'admin':
                    raise PermissionError("Only connection admins can remove members")
        
        with _open_db() as db:
            cur = db.execute(
                "DELETE FROM connection_members WHERE connection_id = ? AND email = ?",
                (conn_id, target_email)
            )
            ok = cur.rowcount > 0
        return ok


    # ── Internal helpers ─────────────────────────────────────────────────────

    def _parse_raw(self, row: dict) -> dict:
        """Parse mdl_manifest TEXT → dict in a raw row."""
        if row and isinstance(row.get("mdl_manifest"), str):
            try:
                row["mdl_manifest"] = json.loads(row["mdl_manifest"])
            except (json.JSONDecodeError, TypeError):
                row["mdl_manifest"] = None
        return row

    def _test_row(self, row: dict) -> Tuple[bool, str]:
        adapter = self._make_adapter(row)
        try:
            ok = adapter.test_connection()
            return ok, "Connection successful" if ok else "Connection failed"
        except Exception as e:
            return False, str(e)
        finally:
            adapter.close()

    def _make_adapter(self, row: dict) -> BaseAdapter:
        t = row.get("db_type", "")
        h = row.get("host", "localhost") or "localhost"
        p = row.get("port")
        db = row.get("database_name", "") or ""
        u = row.get("username") or ""
        pw = row.get("password") or ""
        cs = row.get("connection_string") or None
        dataset_id = row.get("dataset_id") or None
        if t == "postgresql": return PostgreSQLAdapter(h, p, db, u, pw, connection_string=cs)
        if t == "mysql":      return MySQLAdapter(h, p, db, u, pw)
        if t == "mongodb":    return MongoDBAdapter(h, p, db, u, pw, connection_string=cs)
        if t == "sqlite":     return SQLiteAdapter(db)
        if t == "duckdb":     return DuckDBAdapter(db)
        if t == "redis":      return RedisAdapter(h, p, db, u, pw)
        if t == "file":
            tables = {x.strip() for x in db.split(",") if x.strip()}
            from core.storage_writer import storage_writer
            entries = storage_writer.get_storage_entries(list(tables), dataset_id=dataset_id or "")
            if entries:
                return _StorageRegistryAdapter(entries, tables)
            # Fallback: legacy PostgreSQL-based file import
            settings = get_settings()
            pg = PostgreSQLAdapter(
                host=settings.SUPABASE_DB_HOST,
                port=settings.SUPABASE_DB_PORT,
                database=settings.SUPABASE_DB_NAME,
                username=settings.SUPABASE_DB_USER,
                password=settings.SUPABASE_DB_PASSWORD,
            )
            class _LegacyFileAdapter(BaseAdapter):
                def __init__(self, inner, tbs):
                    self.inner = inner
                    self.tbs = tbs
                def test_connection(self): return self.inner.test_connection()
                def list_sources(self):
                    return [s for s in self.inner.list_sources() if s.name in self.tbs]
                def read_data(self, source, limit=10000):
                    return self.inner.read_data(source, limit)
                def close(self): return self.inner.close()
            return _LegacyFileAdapter(pg, tables)
        raise ValueError(f"Unknown db_type: {t}")

    def _to_model(self, row: dict) -> SavedConnection:
        return SavedConnection(
            id=str(row["id"]),
            name=row["name"],
            db_type=row["db_type"],
            host=row.get("host"),
            port=row.get("port"),
            database_name=row.get("database_name", ""),
            username=row.get("username"),
            is_active=bool(row.get("is_active", False)),
            created_at=str(row["created_at"]) if row.get("created_at") else None,
            last_used_at=str(row["last_used_at"]) if row.get("last_used_at") else None,
            connection_string=row.get("connection_string"),
            dataset_id=row.get("dataset_id"),
        )


connection_service = ConnectionService()
