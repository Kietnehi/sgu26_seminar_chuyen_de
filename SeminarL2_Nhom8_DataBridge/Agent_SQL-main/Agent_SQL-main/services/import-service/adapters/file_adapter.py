import io
import os
import json
import tempfile
import pandas as pd
from typing import List, Dict, Any
from .base import ColumnDef, SourceMeta
from .sql_adapter import SQLFileAdapter


def _safe_col(name: str) -> str:
    return str(name).strip().replace(" ", "_").replace("-", "_").replace(".", "_")


def _base_name(filename: str, *suffixes: str) -> str:
    name = filename
    for s in suffixes:
        name = name.removesuffix(s)
    return name.replace("-", "_").replace(" ", "_").replace(".", "_")


class FileAdapter:
    """Parse CSV, Excel, JSON, Parquet, SQL dump, SQLite and DuckDB files into DataFrames."""

    def __init__(self, file_content: bytes, filename: str):
        self._filename = filename.lower()
        self._df_map: Dict[str, pd.DataFrame] = {}
        self._sql_adapter: SQLFileAdapter | None = None
        self._parse(file_content)

    def _parse(self, content: bytes):
        fn = self._filename

        if fn.endswith(".sql"):
            self._sql_adapter = SQLFileAdapter(content, fn)
            return

        if fn.endswith(".parquet"):
            import pyarrow.parquet as pq
            df = pq.read_table(io.BytesIO(content)).to_pandas()
            df.columns = [_safe_col(c) for c in df.columns]
            self._df_map[_base_name(fn, ".parquet")] = df

        elif fn.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
            df.columns = [_safe_col(c) for c in df.columns]
            self._df_map[_base_name(fn, ".csv")] = df

        elif fn.endswith((".xlsx", ".xls")):
            xl = pd.ExcelFile(io.BytesIO(content))
            for sheet in xl.sheet_names:
                df = xl.parse(sheet)
                df.columns = [_safe_col(c) for c in df.columns]
                self._df_map[sheet.replace("-", "_").replace(" ", "_").lower()] = df

        elif fn.endswith(".json"):
            data = json.loads(content)
            if isinstance(data, list):
                df = pd.DataFrame(data)
                df.columns = [_safe_col(c) for c in df.columns]
                self._df_map[_base_name(fn, ".json")] = df
            elif isinstance(data, dict):
                for key, val in data.items():
                    if isinstance(val, list):
                        df = pd.DataFrame(val)
                        df.columns = [_safe_col(c) for c in df.columns]
                        self._df_map[key] = df

        elif fn.endswith((".db", ".sqlite", ".sqlite3")):
            self._parse_sqlite(content)

        elif fn.endswith(".duckdb"):
            self._parse_duckdb(content)

    def _parse_sqlite(self, content: bytes):
        import sqlite3
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        try:
            tmp.write(content)
            tmp.close()
            con = sqlite3.connect(tmp.name)
            tables = [r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()]
            for table in tables:
                df = pd.read_sql_query(f'SELECT * FROM "{table}"', con)
                df.columns = [_safe_col(c) for c in df.columns]
                self._df_map[_safe_col(table)] = df
            con.close()
        finally:
            os.unlink(tmp.name)

    def _parse_duckdb(self, content: bytes):
        import duckdb
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".duckdb")
        try:
            tmp.write(content)
            tmp.close()
            safe_path = tmp.name.replace("\\", "/")
            con = duckdb.connect(safe_path, read_only=True)
            tables = [r[0] for r in con.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name"
            ).fetchall()]
            for table in tables:
                df = con.execute(f'SELECT * FROM "{table}"').df()
                df.columns = [_safe_col(c) for c in df.columns]
                self._df_map[_safe_col(table)] = df
            con.close()
        finally:
            os.unlink(tmp.name)

    def list_sources(self) -> List[SourceMeta]:
        if self._sql_adapter is not None:
            return self._sql_adapter.list_sources()
        result = []
        for name, df in self._df_map.items():
            cols = [ColumnDef(name=c, type=str(df[c].dtype)) for c in df.columns]
            result.append(SourceMeta(name=name, columns=cols, estimated_rows=len(df)))
        return result

    def read_data(self, source: str, limit: int = 10000) -> Dict[str, Any]:
        if self._sql_adapter is not None:
            return self._sql_adapter.read_data(source, limit)
        df = self._df_map.get(source)
        if df is None:
            return {"columns": [], "rows": []}
        df = df.head(limit).where(pd.notna(df), None)
        return {
            "columns": list(df.columns),
            "rows": df.to_dict(orient="records"),
        }
