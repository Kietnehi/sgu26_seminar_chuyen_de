"""Store uploaded files in Supabase Storage and metadata in Supabase Postgres."""

import io
import json
import logging
import re
import uuid
from contextlib import contextmanager
from typing import Dict, List, Optional

import httpx
import psycopg2
import psycopg2.extras

from core.config import get_settings

logger = logging.getLogger(__name__)


def _safe_identifier(name: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_]", "_", str(name or "").strip()).lower()
    safe = re.sub(r"_+", "_", safe).strip("_")
    if not safe or safe[0].isdigit():
        safe = f"table_{safe}"
    return safe[:63]


def _wren_type(dtype: object) -> str:
    raw = str(dtype).lower()
    if "bool" in raw:
        return "boolean"
    if "datetime" in raw or "timestamp" in raw:
        return "timestamp"
    if raw == "date":
        return "date"
    if "int" in raw:
        return "bigint"
    if any(x in raw for x in ("float", "double", "decimal")):
        return "double"
    return "varchar"


def _detect_primary_key(table_name: str, columns: list) -> str:
    names = [c["name"] for c in columns]
    for candidate in ["id", f"{table_name}_id", f"{table_name.rstrip('s')}_id"]:
        if candidate in names:
            return candidate
    return ""


def _infer_relationships(table_infos: list) -> list:
    by_name = {t["logical_name"]: t for t in table_infos}
    id_tables = {t["logical_name"]: t["primary_key"] for t in table_infos if t.get("primary_key")}
    relationships = []

    for table in table_infos:
        source = table["logical_name"]
        for col in table["columns"]:
            col_name = col["name"]
            if not col_name.endswith("_id"):
                continue
            stem = col_name[:-3]
            for target in [stem, f"{stem}s", f"{stem}es"]:
                if target == source or target not in by_name:
                    continue
                target_pk = id_tables.get(target) or "id"
                target_cols = {c["name"] for c in by_name[target]["columns"]}
                if target_pk not in target_cols:
                    continue
                relationships.append({
                    "name": f"{source}_{target}",
                    "models": [source, target],
                    "joinType": "many_to_one",
                    "condition": f'"{source}".{col_name} = "{target}".{target_pk}',
                    "fromTable": source,
                    "fromColumn": col_name,
                    "toTable": target,
                    "toColumn": target_pk,
                })
                break
    return relationships


def _build_mdl(table_infos: list, relationships: list) -> dict:
    rel_by_source: dict = {}
    for rel in relationships:
        rel_by_source.setdefault(rel["fromTable"], []).append(rel)

    models = []
    for table in table_infos:
        name = table["logical_name"]
        columns = [{"name": c["name"], "type": c["type"]} for c in table["columns"]]
        for rel in rel_by_source.get(name, []):
            target = rel["toTable"]
            if not any(c["name"] == target for c in columns):
                columns.append({"name": target, "type": target, "relationship": rel["name"]})
        model = {
            "name": name,
            "tableReference": {"catalog": "memory", "schema": "main", "table": name},
            "columns": columns,
        }
        if table.get("primary_key"):
            model["primaryKey"] = table["primary_key"]
        models.append(model)

    return {
        "catalog": "wren",
        "schema": "main",
        "models": models,
        "relationships": [
            {"name": r["name"], "models": r["models"], "joinType": r["joinType"], "condition": r["condition"]}
            for r in relationships
        ],
    }


@contextmanager
def _open_db(settings=None):
    settings = settings or get_settings()
    conn = psycopg2.connect(settings.database_url)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _json_value(value, default):
    if value in (None, ""):
        return default
    if isinstance(value, str):
        return json.loads(value)
    return value


class StorageWriter:
    def __init__(self):
        self._settings = get_settings()

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._settings.SUPABASE_SERVICE_ROLE_KEY}"}

    def _base(self) -> str:
        return f"{self._settings.SUPABASE_URL}/storage/v1"

    def ensure_metadata_schema(self) -> None:
        with _open_db(self._settings) as db, db.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS public.datasets (
                    id text PRIMARY KEY,
                    user_id text NOT NULL,
                    name text NOT NULL,
                    original_filename text NOT NULL,
                    source_format text NOT NULL,
                    raw_storage_path text NOT NULL,
                    raw_file_size bigint,
                    status text NOT NULL DEFAULT 'ready',
                    created_at timestamptz NOT NULL DEFAULT now(),
                    updated_at timestamptz NOT NULL DEFAULT now()
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS public.dataset_tables (
                    id text PRIMARY KEY,
                    dataset_id text NOT NULL REFERENCES public.datasets(id) ON DELETE CASCADE,
                    logical_name text NOT NULL,
                    source_table_name text,
                    parquet_storage_path text NOT NULL,
                    columns jsonb NOT NULL DEFAULT '[]'::jsonb,
                    row_count bigint NOT NULL DEFAULT 0,
                    primary_key text,
                    relationships jsonb NOT NULL DEFAULT '[]'::jsonb,
                    created_at timestamptz NOT NULL DEFAULT now(),
                    UNIQUE (dataset_id, logical_name)
                )
            """)

    def _upload_bytes(self, file_bytes: bytes, storage_path: str) -> None:
        bucket = self._settings.SUPABASE_BUCKET
        resp = httpx.post(
            f"{self._base()}/object/{bucket}/{storage_path}",
            content=file_bytes,
            headers={**self._headers(), "Content-Type": "application/octet-stream", "x-upsert": "true"},
            timeout=120.0,
        )
        resp.raise_for_status()

    def create_file_dataset(
        self,
        *,
        file_bytes: bytes,
        original_filename: str,
        source_format: str,
        tables: Dict[str, object],
        user_id: str = "public",
        name: Optional[str] = None,
    ) -> dict:
        """Upload file + Parquet tables to Storage and save metadata to Supabase Postgres."""
        import pandas as pd

        self.ensure_metadata_schema()
        dataset_id = str(uuid.uuid4())
        dataset_name = name or original_filename
        raw_name = original_filename.replace("\\", "/").split("/")[-1] or "upload.bin"
        raw_storage_path = f"{user_id}/{dataset_id}/raw/{raw_name}"
        self._upload_bytes(file_bytes, raw_storage_path)

        used_names: set = set()
        table_infos = []
        parquet_payloads = []

        for source_name, df_obj in tables.items():
            df = df_obj.copy() if isinstance(df_obj, pd.DataFrame) else pd.DataFrame(df_obj)
            logical_name = _safe_identifier(source_name)
            base_name = logical_name
            i = 2
            while logical_name in used_names:
                suffix = f"_{i}"
                logical_name = f"{base_name[:63 - len(suffix)]}{suffix}"
                i += 1
            used_names.add(logical_name)

            df.columns = [_safe_identifier(c) for c in df.columns]
            df = df.where(pd.notna(df), None)

            buf = io.BytesIO()
            df.to_parquet(buf, index=False, engine="pyarrow")
            parquet_storage_path = f"{user_id}/{dataset_id}/tables/{logical_name}.parquet"
            parquet_payloads.append((parquet_storage_path, buf.getvalue()))

            columns = [{"name": str(c), "type": _wren_type(df[c].dtype)} for c in df.columns]
            table_infos.append({
                "id": str(uuid.uuid4()),
                "dataset_id": dataset_id,
                "logical_name": logical_name,
                "source_table_name": str(source_name),
                "parquet_storage_path": parquet_storage_path,
                "columns": columns,
                "row_count": int(len(df)),
                "primary_key": _detect_primary_key(logical_name, columns),
                "relationships": [],
            })

        relationships = _infer_relationships(table_infos)
        rels_by_table: dict = {}
        for rel in relationships:
            rels_by_table.setdefault(rel["fromTable"], []).append({
                "to_table": rel["toTable"],
                "from_column": rel["fromColumn"],
                "to_column": rel["toColumn"],
                "type": rel["joinType"],
                "name": rel["name"],
            })
        for table in table_infos:
            table["relationships"] = rels_by_table.get(table["logical_name"], [])

        for storage_path, payload in parquet_payloads:
            self._upload_bytes(payload, storage_path)

        mdl_manifest = _build_mdl(table_infos, relationships)

        with _open_db(self._settings) as db, db.cursor() as cur:
            cur.execute("""
                INSERT INTO public.datasets
                    (id, user_id, name, original_filename, source_format,
                     raw_storage_path, raw_file_size, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'ready')
            """, (dataset_id, user_id, dataset_name, original_filename,
                  source_format, raw_storage_path, len(file_bytes)))
            for table in table_infos:
                cur.execute("""
                    INSERT INTO public.dataset_tables
                        (id, dataset_id, logical_name, source_table_name,
                         parquet_storage_path, columns, row_count, primary_key, relationships)
                    VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s::jsonb)
                """, (
                    table["id"], table["dataset_id"], table["logical_name"],
                    table["source_table_name"], table["parquet_storage_path"],
                    json.dumps(table["columns"]), table["row_count"],
                    table["primary_key"] or None,
                    json.dumps(table["relationships"]),
                ))

        return {
            "dataset_id": dataset_id,
            "raw_storage_path": raw_storage_path,
            "tables": table_infos,
            "mdl_manifest": mdl_manifest,
        }

    def get_dataset_tables(self, dataset_id: str) -> Dict[str, dict]:
        if not dataset_id:
            return {}
        try:
            self.ensure_metadata_schema()
            with _open_db(self._settings) as db, db.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("""
                    SELECT logical_name, source_table_name, parquet_storage_path,
                           columns, row_count, primary_key, relationships
                    FROM public.dataset_tables
                    WHERE dataset_id = %s
                    ORDER BY logical_name
                """, (dataset_id,))
                result = {}
                for row in cur.fetchall():
                    d = dict(row)
                    d["columns"] = _json_value(d["columns"], [])
                    d["relationships"] = _json_value(d["relationships"], [])
                    result[d["logical_name"]] = d
                return result
        except Exception as e:
            logger.error(f"get_dataset_tables(%s): %s", dataset_id, e)
            return {}

    def get_storage_entries(self, logical_names: List[str], dataset_id: str = "") -> Dict[str, dict]:
        if not dataset_id:
            return {}
        entries = self.get_dataset_tables(dataset_id)
        if not logical_names:
            return entries
        wanted = set(logical_names)
        return {k: v for k, v in entries.items() if k in wanted}

    def get_signed_url(self, storage_path: str, expires_in: int = 3600) -> str:
        bucket = self._settings.SUPABASE_BUCKET
        resp = httpx.post(
            f"{self._base()}/object/sign/{bucket}/{storage_path}",
            json={"expiresIn": expires_in},
            headers={**self._headers(), "Content-Type": "application/json"},
            timeout=10.0,
        )
        resp.raise_for_status()
        signed = resp.json().get("signedURL", "")
        if not signed.startswith("http"):
            if signed.startswith("/object/"):
                signed = "/storage/v1" + signed
            return f"{self._settings.SUPABASE_URL}{signed}"
        return signed

    def download_file(self, storage_path: str) -> bytes:
        bucket = self._settings.SUPABASE_BUCKET
        resp = httpx.get(
            f"{self._base()}/object/{bucket}/{storage_path}",
            headers=self._headers(),
            timeout=120.0,
        )
        resp.raise_for_status()
        return resp.content

    def delete_dataset(self, dataset_id: str) -> None:
        if not dataset_id:
            return
        try:
            entries = self.get_dataset_tables(dataset_id)
            prefixes = [e["parquet_storage_path"] for e in entries.values()]
            with _open_db(self._settings) as db, db.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("SELECT raw_storage_path FROM public.datasets WHERE id = %s", (dataset_id,))
                row = cur.fetchone()
                if row:
                    prefixes.append(row["raw_storage_path"])
            if prefixes:
                bucket = self._settings.SUPABASE_BUCKET
                httpx.request(
                    "DELETE",
                    f"{self._base()}/object/{bucket}",
                    json={"prefixes": prefixes},
                    headers={**self._headers(), "Content-Type": "application/json"},
                    timeout=30.0,
                )
            with _open_db(self._settings) as db, db.cursor() as cur:
                cur.execute("DELETE FROM public.datasets WHERE id = %s", (dataset_id,))
        except Exception as e:
            logger.error(f"delete_dataset(%s): %s", dataset_id, e)

    def delete_logical_table(self, logical_name: str):
        logger.warning("delete_logical_table(%s) is deprecated; delete by dataset_id instead", logical_name)

    def list_registry(self) -> List[dict]:
        try:
            self.ensure_metadata_schema()
            with _open_db(self._settings) as db, db.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("""
                    SELECT d.id AS dataset_id, d.name, d.original_filename,
                           t.logical_name, t.parquet_storage_path, t.row_count,
                           d.created_at
                    FROM public.datasets d
                    JOIN public.dataset_tables t ON t.dataset_id = d.id
                    ORDER BY d.created_at DESC, t.logical_name
                """)
                return [dict(r) for r in cur.fetchall()]
        except Exception as e:
            logger.error("list_registry: %s", e)
            return []


storage_writer = StorageWriter()
