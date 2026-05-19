import duckdb
from typing import List, Dict, Any
from .base import BaseAdapter, ColumnDef, SourceMeta


class DuckDBAdapter(BaseAdapter):
    def __init__(self, file_path: str):
        self._file_path = file_path or ":memory:"
        self._conn: duckdb.DuckDBPyConnection | None = None

    def _connect(self):
        if self._conn is None:
            # read_only=True prevents file locking conflicts with query-service
            self._conn = duckdb.connect(self._file_path, read_only=True)

    def test_connection(self) -> bool:
        try:
            self._connect()
            self._conn.execute("SELECT 1")
            return True
        except Exception:
            return False

    def list_sources(self) -> List[SourceMeta]:
        self._connect()
        tables = self._conn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name"
        ).fetchall()

        result = []
        for (table_name,) in tables:
            cols_rows = self._conn.execute(
                "SELECT column_name, data_type FROM information_schema.columns "
                "WHERE table_schema='main' AND table_name=? ORDER BY ordinal_position",
                [table_name],
            ).fetchall()
            cols = [ColumnDef(name=r[0], type=r[1] or "VARCHAR") for r in cols_rows]
            count_row = self._conn.execute(f'SELECT COUNT(*) FROM "{table_name}"').fetchone()
            row_count = count_row[0] if count_row else 0
            result.append(SourceMeta(name=table_name, columns=cols, estimated_rows=row_count))
        return result

    def read_data(self, source: str, limit: int = 10000) -> Dict[str, Any]:
        self._connect()
        rel = self._conn.execute(f'SELECT * FROM "{source}" LIMIT {limit}')
        rows = rel.fetchall()
        columns = [desc[0] for desc in rel.description] if rel.description else []
        return {"columns": columns, "rows": [dict(zip(columns, r)) for r in rows]}

    def generate_mdl(self) -> Dict[str, Any]:
        """Generate a WrenAI MDL manifest from DuckDB schema."""
        self._connect()
        tables_rows = self._conn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name"
        ).fetchall()

        models = []
        for (table_name,) in tables_rows:
            cols_rows = self._conn.execute(
                "SELECT column_name, data_type FROM information_schema.columns "
                "WHERE table_schema='main' AND table_name=? ORDER BY ordinal_position",
                [table_name],
            ).fetchall()
            columns = [
                {"name": col_name, "type": data_type or "VARCHAR", "isCalculated": False}
                for col_name, data_type in cols_rows
            ]
            models.append({
                "name": table_name,
                "tableReference": {"schema": "main", "table": table_name},
                "columns": columns,
                "primaryKey": "",
            })

        return {
            "catalog": "duckdb",
            "schema": "main",
            "models": models,
            "relationships": [],
            "views": [],
            "metrics": [],
        }

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None
