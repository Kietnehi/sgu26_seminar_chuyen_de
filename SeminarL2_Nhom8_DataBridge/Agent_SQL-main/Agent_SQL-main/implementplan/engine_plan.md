# Kế hoạch Tích hợp Semantic Engine (WrenAI Architecture) vào Agent_SQL

## Bối cảnh
Dựa trên `main_plan.md`, hệ thống Agent_SQL sẽ được nâng cấp từ việc sinh và chạy Raw SQL sang mô hình **Semantic Engine** tương tự WrenAI. Lớp **Semantic Translation** sẽ được chèn vào giữa `nl2sql-service` và `query-service`. Thay vì LLM sinh trực tiếp Dialect SQL, LLM sẽ dựa trên MDL (Model Definition Layer) để sinh Semantic SQL (hoặc ANSI SQL). Sau đó, Query Service sẽ dùng `wren-core-py` để phân tích ngữ nghĩa (độ phân giải Relationship/JOIN) và dịch sang Dialect SQL tương ứng trước khi thực thi.

---

## User Review Required

> [!IMPORTANT]
> **Sử dụng `wren-core-py` làm Core Engine**
> Như đã thống nhất, chúng ta sẽ sử dụng `wren-core-py` thay vì tự code parse AST bằng `sqlglot`. Điều này có các tác động sau:
> 1. **Code gọn nhẹ**: Không phải tự viết logic parse AST phức tạp để biến các reference (ví dụ: `TableA.TableB.column_name`) thành các câu lệnh JOIN rườm rà. `wren-core-py` xử lý hoàn hảo việc này.
> 2. **Chuẩn xác**: Engine này được bảo chứng bởi WrenAI.
> 3. **Docker Build**: Cần thêm bước đảm bảo môi trường Docker (`python:3.10-slim` hiện tại) có thể cài đặt `wren-core-py` mượt mà (sử dụng pre-built wheel).

---

## Open Questions

> [!WARNING]
> **Q1: Mức độ ưu tiên cho MongoDB**
> `wren-core-py` cực mạnh trong việc chuyển Semantic SQL -> Dialect SQL (Postgres, MySQL...). Tuy nhiên, nó KHÔNG hỗ trợ sinh MongoDB Aggregation Pipeline gốc.
> Việc dịch SQL AST sang MongoDB Aggregation Pipeline là một task khá phức tạp (Phase 4). Bạn có muốn ưu tiên hoàn thiện luồng Semantic Translation cho các RDBMS (PostgreSQL, MySQL, SQLite) trước rồi làm MongoDB sau, hay phải làm đồng thời?

---

## Proposed Changes

### Phase 1: Xây dựng MDL (Model Definition Layer)

#### [NEW] [mdl.py](file:///home/traductoan/Agent_SQL/services/query-service/schemas/mdl.py)
Tạo cấu trúc Pydantic models cho MDL Manifest (`Column`, `Model`, `Relationship`, `MDLManifest`) để dùng chung trong `query-service`.

#### [NEW] [mdl.py](file:///home/traductoan/Agent_SQL/services/import-service/schemas/mdl.py)
Copy cấu trúc tương tự (hoặc tạo shared module) cho `import-service`.

#### [MODIFY] `import-service/services/connection_service.py` (hoặc module xử lý import)
- Bổ sung logic: Sau khi test connection thành công, quét raw schema (tables, columns, foreign keys).
- Phân tích và sinh ra file JSON/Dict theo chuẩn `MDLManifest` của WrenAI.
- Lưu trữ MDL Manifest (có thể thêm trường `mdl_manifest` vào bảng `public.saved_connections` hoặc tạo file JSON trong Redis/Disk).

### Phase 2: Tích hợp Query Translator vào Query Service (`wren-core-py`)

#### [MODIFY] `query-service/requirements.txt`
- Thêm `wren-core-py==0.3.0`.

#### [MODIFY] `query-service/services/query_service.py`
- Sửa hàm `execute()`:
  1. Lấy connection đang active và đọc MDL Manifest JSON.
  2. Khởi tạo `SessionContext(mdl_base64=encode_base64(manifest), data_source=db_type)`.
  3. Dịch `semantic_sql` (đầu vào) sang `dialect_sql` bằng `ctx.transform_sql(semantic_sql)`.
  4. Thực thi `dialect_sql` thông qua `database.py` (hoặc external executor).

### Phase 3: Cập nhật NL2SQL Agent

#### [MODIFY] `nl2sql-service/services/nl2sql_service.py` & `nl2sql-service/core/schema_cache.py`
- Điều chỉnh luồng lấy schema: Fetch MDL Manifest JSON thay vì raw markdown schema từ Query Service.

#### [MODIFY] `nl2sql-service/core/prompts.py`
- Cập nhật `ARCHITECT_AGENT_PROMPT` và `SQL_GENERATOR_AGENT_PROMPT`:
  - Input schema sẽ là định dạng MDL.
  - Hướng dẫn LLM sinh **Semantic SQL**:
    > *"You are querying a Semantic Layer. You don't need to write complex JOINs if a relationship exists. Just use `TableA.TableB.column_name`. The system will transpile it to actual SQL."*

### Phase 4: Xử lý Multi-Datasource & MongoDB (Dự phòng)

#### [NEW] `query-service/core/mongo_translator.py`
- Viết adapter đọc Semantic SQL và chuyển thành MongoDB Aggregation Pipeline `[{"$match": ...}, {"$group": ...}]`. (Vì `wren-core-py` trả ra SQL, ta phải parse ngược lại cái SQL đó hoặc dùng cách khác cho MongoDB).

#### [MODIFY] `query-service/services/query_service.py`
- Tích hợp logic: nếu `db_type == 'mongodb'`, có thể fallback về luồng sinh MQL trực tiếp từ LLM hoặc đi qua `mongo_translator.py`.

---

## Verification Plan

### Automated Tests
- Viết test unit trong `query-service` kiểm tra hàm dịch của `wren-core-py` (nhập Semantic SQL có chứa ngầm định JOIN, output ra Dialect SQL chuẩn).
- Viết test cho `import-service` kiểm tra việc sinh MDL JSON từ bảng có Foreign Key đúng chuẩn WrenAI.

### Manual Verification
1. Dựng lại Docker để build `wren-core-py` trong `query-service`.
2. Chạy Import Service kết nối tới PostgreSQL test.
3. Kiểm tra MDL Manifest JSON sinh ra.
4. Mở Frontend, chat: *"Lấy thông tin order và tên user tương ứng"*.
5. Quan sát NL2SQL sinh SQL dạng Semantic (`SELECT order.id, order.user.name FROM order...`).
6. Quan sát Query Service gọi `transform_sql` và dịch thành SQL chứa `INNER JOIN`.
7. Trả kết quả bảng thành công.
