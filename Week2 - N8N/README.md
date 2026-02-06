# Week 2 — N8N (Hướng dẫn chi tiết)

Mục tiêu
- Thư mục này gồm cấu hình, dữ liệu và script để chạy một môi trường n8n (workflow automation) cục bộ, kèm hướng dẫn phát triển custom nodes và sao lưu dữ liệu.

Cấu trúc thư mục và mô tả tệp
- `clean_msg.js` — Script xử lý/làm sạch tin nhắn hoặc dữ liệu đầu vào trước khi đưa vào workflow.
- `docker-compose.yml` — Tập tin Docker Compose cấu hình để chạy n8n (có thể kèm dịch vụ phụ như DB, Redis tùy cấu hình).
- `n8n_account.txt` — Ghi chú hoặc thông tin đăng nhập (nếu có). Không lưu mật khẩu plain-text trên repository public.
- `promt.txt` — Các mẫu prompt / template dùng cho tích hợp AI hoặc step trong workflow.
- `image/` — Hình ảnh minh họa hoặc tài sản được dùng trong README / workflows.
- `n8n_data/` — Dữ liệu persist của n8n (volume hoặc thư mục mount):
  - `config/` — cấu hình bổ sung (nếu tồn tại).
  - `database.sqlite`, `database.sqlite-shm`, `database.sqlite-wal`, `crash.journal` — file SQLite và nhật ký; lưu ý vấn đề đồng thời khi container chạy.
  - `nodes/` — custom nodes (mỗi node có `package.json` khi cần các dependency).

Yêu cầu trước khi chạy
- Cài Docker Desktop (Windows) hoặc Docker Engine + Docker Compose.
- (Tùy chọn) Node.js & npm nếu bạn phát triển hoặc build custom nodes.

Cách khởi động nhanh (Docker Compose)
1. Mở terminal tại thư mục chứa `docker-compose.yml`:

```bash
cd "Week2 - N8N"
docker-compose up -d
```

2. Kiểm tra container chạy:

```bash
docker-compose ps
docker logs -f <n8n_service_name>
```

3. Truy cập giao diện n8n (mặc định): mở `http://localhost:5678` (hoặc port được chỉ định trong `docker-compose.yml`).

Cấu hình biến môi trường thường dùng
- `N8N_BASIC_AUTH_ACTIVE=true` — bật xác thực cơ bản.
- `N8N_BASIC_AUTH_USER` / `N8N_BASIC_AUTH_PASSWORD` — user và password cho basic auth.
- `WEBHOOK_URL` — URL công khai nếu cần webhook từ bên ngoài.
- `DB_TYPE` / `DB_POSTGRES_*` — nếu chuyển từ SQLite sang PostgreSQL.

Phát triển custom nodes
1. Vào thư mục nodes:

```bash
cd "Week2 - N8N"/n8n_data/nodes
```

2. Cài dependency và build (nếu cần):

```bash
npm install
# npm run build  # nếu node có bước build
```

3. Sau khi sửa code node, restart container n8n để nạp lại nodes:

```bash
docker-compose restart <n8n_service_name>
```

Data persistence và sao lưu
- `n8n_data` nên được mount ra volume hoặc thư mục host (đã có). Để sao lưu database SQLite, dừng container trước khi copy file để tránh corruption:

```bash
docker-compose down
cp -r "Week2 - N8N"/n8n_data "../backup/n8n_data-$(date +%F)"
```

Lưu ý bảo mật
- Không commit mật khẩu hoặc secrets vào repo. Dùng `.env` (không commit) hoặc secret manager.
- Nếu bật basic auth, đảm bảo dùng mật khẩu mạnh và HTTPS khi public.

Khắc phục sự cố thường gặp
- Nếu n8n không khởi động: kiểm tra logs với `docker logs` và `docker-compose ps`.
- Lỗi sqlite corrupted: dừng container trước khi sửa; xem file `.journal` để chi tiết.
- Port conflict: kiểm tra port trong `docker-compose.yml` và đảm bảo không bị trùng.

Ví dụ cấu hình nhanh trong `docker-compose.yml` (tham khảo)

```yaml
version: '3.7'
services:
  n8n:
    image: n8nio/n8n:latest
    ports:
      - "5678:5678"
    volumes:
      - ./n8n_data:/home/node/.n8n
    environment:
      - N8N_BASIC_AUTH_ACTIVE=true
      - N8N_BASIC_AUTH_USER=admin
      - N8N_BASIC_AUTH_PASSWORD=changeme
```

Tài liệu & tham khảo
- Trang chính: https://docs.n8n.io/
- Hướng dẫn custom nodes: https://docs.n8n.io/nodes/creating-nodes/

Ghi chú cuối
- Kiểm tra nội dung `n8n_account.txt` để biết các thông tin đăng nhập hoặc cấu hình đã lưu.
- Nếu cần, tôi có thể:
  - chạy `docker-compose up` để thử khởi động môi trường,
  - hoặc tạo file `.env.example` cho mọi biến môi trường cần thiết.

Liên kết file
- File hiện tại: [Week2 - N8N/README.md](Week2%20-%20N8N/README.md)
