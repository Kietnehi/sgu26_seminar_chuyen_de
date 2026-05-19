import pymysql
import pymysql.cursors
from typing import List, Dict, Any
from .base import BaseAdapter, ColumnDef, SourceMeta


class MySQLAdapter(BaseAdapter):
    def __init__(self, host: str, port: int, database: str, username: str, password: str):
        self._params = {
            "host": host,
            "port": port or 3306,
            "db": database,
            "user": username or "root",
            "password": password or "",
            "connect_timeout": 5,
            "cursorclass": pymysql.cursors.DictCursor,
        }
        self._conn = None

    def _connect(self):
        if self._conn is None:
            self._conn = pymysql.connect(**self._params)

    def test_connection(self) -> bool:
        try:
            self._connect()
            with self._conn.cursor() as cur:
                cur.execute("SELECT 1")
            return True
        except Exception:
            return False

    def list_sources(self) -> List[SourceMeta]:
        self._connect()
        with self._conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            tables = [list(r.values())[0] for r in cur.fetchall()]

        result = []
        for table_name in tables:
            cols = self._get_columns(table_name)
            result.append(SourceMeta(name=table_name, columns=cols))
        return result

    def _get_columns(self, table_name: str) -> List[ColumnDef]:
        with self._conn.cursor() as cur:
            cur.execute(f"DESCRIBE `{table_name}`")
            return [ColumnDef(name=r["Field"], type=r["Type"]) for r in cur.fetchall()]

    def read_data(self, source: str, limit: int = 10000) -> Dict[str, Any]:
        self._connect()
        with self._conn.cursor() as cur:
            cur.execute(f"SELECT * FROM `{source}` LIMIT %s", (limit,))
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []
            return {"columns": columns, "rows": list(rows)}

    def generate_mdl(self) -> Dict[str, Any]:
        """Generate a WrenAI MDL Manifest from the MySQL schema."""
        self._connect()
        models = []
        relationships = []
        
        with self._conn.cursor() as cur:
            # 1. Fetch tables
            cur.execute("SHOW TABLES")
            tables = [list(r.values())[0] for r in cur.fetchall()]
            
            # 2. Fetch primary keys
            db_name = self._params.get("db")
            cur.execute(f"""
                SELECT TABLE_NAME, COLUMN_NAME
                FROM information_schema.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = '{db_name}' AND CONSTRAINT_NAME = 'PRIMARY'
            """)
            pks = {}
            for row in cur.fetchall():
                pks[row['TABLE_NAME']] = row['COLUMN_NAME']

            # 3. Build models
            for table in tables:
                cols = self._get_columns(table)
                model_cols = []
                for c in cols:
                    model_cols.append({
                        "name": c.name,
                        "type": c.type,
                        "is_calculated": False
                    })
                models.append({
                    "name": table,
                    "table_reference": {"catalog": "", "schema": db_name, "table": table},
                    "columns": model_cols,
                    "primary_key": pks.get(table)
                })
                
            # 4. Fetch foreign keys for relationships
            cur.execute(f"""
                SELECT
                    TABLE_NAME, 
                    COLUMN_NAME, 
                    REFERENCED_TABLE_NAME,
                    REFERENCED_COLUMN_NAME 
                FROM 
                    information_schema.KEY_COLUMN_USAGE
                WHERE REFERENCED_TABLE_SCHEMA = '{db_name}'
            """)
            fks = cur.fetchall()
            
            for fk in fks:
                source_table = fk['TABLE_NAME']
                source_col = fk['COLUMN_NAME']
                target_table = fk['REFERENCED_TABLE_NAME']
                target_col = fk['REFERENCED_COLUMN_NAME']
                
                rel_name = f"{source_table}_{target_table}"
                relationships.append({
                    "name": rel_name,
                    "models": [source_table, target_table],
                    "join_type": "many_to_one",
                    "condition": f"{source_table}.{source_col} = {target_table}.{target_col}"
                })
                
                for m in models:
                    if m["name"] == source_table:
                        for c in m["columns"]:
                            if c["name"] == source_col:
                                c["relationship"] = rel_name

        manifest = {
            "catalog": "my_catalog",
            "schema": db_name,
            "data_source": "MYSQL",
            "models": models,
            "relationships": relationships
        }
        return manifest

    def close(self):
        if self._conn:
            try:
                self._conn.close()
            except Exception:
                pass
            self._conn = None
