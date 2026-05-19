# Kế hoạch tích hợp kiến trúc WrenAI vào Agent_SQL

Dựa trên cấu trúc project `Agent_SQL` hiện tại (Python/FastAPI microservices), đây là kế hoạch chi tiết để biến hệ thống của bạn thành một "Semantic Engine" hoạt động giống như WrenAI.

Hiện tại, `query-service` của bạn đang nhận SQL từ `nl2sql-service` và chạy thẳng xuống database (PostgreSQL/MongoDB). Để giống WrenAI, chúng ta cần chèn một lớp **Semantic Translation** vào giữa.

## Lựa chọn Công nghệ cốt lõi (Core Engine)

Để làm tính năng dịch SQL như WrenAI trong Python, chúng ta có 2 option:

1. **Sử dụng `wren-core-py` (Khuyên dùng)**: Đây là thư viện Python chính thức của WrenAI (được bind từ Rust/DataFusion). Nó parse MDL JSON và dịch Semantic SQL ra Dialect SQL cực chuẩn.
2. **Sử dụng `sqlglot` (Thuần Python)**: Tự build một semantic engine bằng cách dùng `sqlglot` để parse AST, sau đó tự map column/relationship và transpile ra các dialect khác. Cách này control 100% nhưng rất tốn công maintain.

Kế hoạch dưới đây sẽ đi theo hướng **Option 1 (Dùng `wren-core-py` hoặc `sqlglot` làm core)**.

---

## Phase 1: Xây dựng MDL (Model Definition Layer)

Hiện tại, `import-service` và `database.py` của bạn đang lấy raw schema trực tiếp từ `information_schema`. Chúng ta cần nâng cấp để nó sinh ra một **Semantic Manifest**.

### Task 1.1: Định nghĩa cấu trúc MDL trong Python
Thêm Pydantic models vào `query-service/schemas` và `import-service/schemas`:

```python
# services/query-service/schemas/mdl.py
from pydantic import BaseModel
from typing import List, Optional

class Column(BaseModel):
    name: str
    type: str
    expression: Optional[str] = None
    relationship: Optional[str] = None
    is_calculated: bool = False

class Model(BaseModel):
    name: str
    table_reference: str
    columns: List[Column]
    primary_key: Optional[str] = None

class Relationship(BaseModel):
    name: str
    models: List[str] # [TableA, TableB]
    join_type: str    # "many_to_one"
    condition: str    # "TableA.id = TableB.a_id"

class MDLManifest(BaseModel):
    catalog: str
    schema: str
    data_source: str  # POSTGRES, MYSQL, MONGODB
    models: List[Model]
    relationships: List[Relationship]
```

### Task 1.2: Cập nhật Import Service
Sửa `import-service` để khi user connect database mới, ngoài việc test connection, service sẽ quét database và **tự động generate file JSON MDLManifest** lưu vào DB hoặc Redis, thay vì chỉ lưu connection string.

---

## Phase 2: Tích hợp Query Translator vào Query Service

Đây là trái tim của hệ thống. `nl2sql-service` sẽ sinh ra SQL dựa trên MDL (Semantic SQL), và `query-service` sẽ dịch nó.

### Task 2.1: Cài đặt engine
Thêm thư viện vào `services/query-service/requirements.txt`:
```text
wren-core-py==0.3.0  # Hoặc sqlglot==23.0.0
```

### Task 2.2: Sửa đổi `query_service.py`
Trong `services/query-service/services/query_service.py`, sửa hàm `execute` để có bước DỊCH SQL trước khi chạy:

```python
# services/query-service/services/query_service.py
from wren_core import SessionContext

class QueryService:
    def execute(self, semantic_sql: str) -> QueryResult:
        # 1. Lấy Active Connection & MDL Manifest tương ứng
        conn = get_active_connection()
        manifest_json = get_mdl_manifest_for_connection(conn["id"])
        
        # 2. Khởi tạo Semantic Context (giống WrenAI)
        ctx = SessionContext(
            mdl_base64=encode_base64(manifest_json), 
            data_source=conn["db_type"].upper() # POSTGRES, MYSQL...
        )
        
        # 3. Dịch Semantic SQL -> Dialect SQL (VD: dịch sang cú pháp Postgres)
        try:
            dialect_sql = ctx.transform_sql(semantic_sql)
            logger.info(f"Translated SQL: {dialect_sql}")
        except Exception as e:
            return QueryResult(success=False, error=f"Translation Error: {e}")
            
        # 4. Thực thi Dialect SQL trên external DB
        if is_sql_type(conn.get("db_type")):
            return self._exec_external(dialect_sql, conn)
        elif conn.get("db_type") == "mongodb":
            # Xử lý MongoDB pipeline
            pass
```

---

## Phase 3: Cập nhật NL2SQL Agent

LLM hiện tại đang prompt để sinh ra SQL chuẩn của database. Cần sửa prompt để LLM sinh ra **Semantic SQL**.

### Task 3.1: Sửa đổi Prompt trong `nl2sql-service`
Trong `services/nl2sql-service/services/agents/...`, thay vì truyền raw schema vào prompt, hãy truyền **MDL Definitions** (các models, relationships, calculated columns).

Hướng dẫn LLM:
> *"You are querying a Semantic Layer. You don't need to write complex JOINs if a relationship exists. Just use `TableA.TableB.column_name`. The system will transpile it to actual SQL."*

---

## Phase 4: Xử lý Đa Cấu Trúc (Multi-Datasource) bao gồm MongoDB

WrenAI xử lý SQL databases rất tốt, nhưng với **MongoDB** (như `database.py` của bạn đang hỗ trợ), ta cần một Adapter đặc biệt.

### Task 4.1: SQL to MongoDB Pipeline
WrenAI không support MongoDB gốc. Vì vậy trong `query-service`:
1. Nếu `data_source == 'MONGODB'`: 
2. LLM sẽ trả về ANSI SQL (hoặc Semantic SQL).
3. Dùng thư viện như `mquery` hoặc viết adapter dùng `sqlglot` để dịch SQL AST thành MongoDB Aggregation Pipeline `[{"$match": ...}, {"$group": ...}]`.
4. Gọi `execute_mongodb_query` trong `database.py`.

---

## Lộ trình triển khai (Roadmap)

1. **Bước 1 (Tuần 1):** Định nghĩa Pydantic Models cho MDL trong `query-service`. Cập nhật `import-service` để tự động sinh MDL JSON khi import DB Postgres/MySQL.
2. **Bước 2 (Tuần 2):** Cài đặt `wren-core-py` hoặc `sqlglot` vào `query-service`. Viết unit test cho hàm dịch SQL: `Semantic SQL` -> `Postgres SQL`.
3. **Bước 3 (Tuần 3):** Gắn hàm dịch vào `query_service.py` -> `execute()`. Cập nhật prompt của `nl2sql-service` để LLM hiểu cấu trúc MDL.
4. **Bước 4 (Tuần 4):** Xử lý edge case: MongoDB. Viết SQL-to-Mongo translator adapter.

## ❓ Câu hỏi xác nhận

1. Bạn muốn dùng thư viện `wren-core-py` (bindings Rust) hay muốn tự build parser bằng Python thuần với `sqlglot`? (Khuyên dùng `wren-core-py` nếu muốn làm chuẩn như Wren).
2. Hiện tại project có xử lý query MongoDB. Bạn có muốn ưu tiên xử lý SQL translation cho Postgres/MySQL trước, phần Mongo làm sau hay không?
