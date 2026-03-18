# Week5-AdvCodingGenAI

> **Sinh viên:** Truong Phu Kiet — **MSSV:** 3122411109  
> **Môn học:** Seminar chuyên đề — **Tuần 5:** Advanced Coding with GenAI  
> **Tài liệu tham khảo:** *2025 - Supercharged Coding with GenAI* (Packt) — Chương 6 & 7

---

## Mục lục

1. [Tổng quan dự án](#1-tổng-quan-dự-án)
2. [Cấu trúc thư mục](#2-cấu-trúc-thư-mục)
3. [Kiến trúc hệ thống](#3-kiến-trúc-hệ-thống)
4. [Chi tiết từng thành phần](#4-chi-tiết-từng-thành-phần)
   - [4.1 Flask API (app.py)](#41-flask-api-apppy)
   - [4.2 Hệ thống Prompt](#42-hệ-thống-prompt)
   - [4.3 Script tự động hóa OpenAI API](#43-script-tự-động-hóa-openai-api)
   - [4.4 Mẫu refactor Copilot (cot_copilot.py)](#44-mẫu-refactor-copilot-cot_copilotpy)
5. [Hướng dẫn cài đặt và chạy](#5-hướng-dẫn-cài-đặt-và-chạy)
   - [5.1 Yêu cầu hệ thống](#51-yêu-cầu-hệ-thống)
   - [5.2 Chạy Flask API local](#52-chạy-flask-api-local)
   - [5.3 Chạy bằng Docker](#53-chạy-bằng-docker)
   - [5.4 Chạy script gọi OpenAI API](#54-chạy-script-gọi-openai-api)
6. [API Reference](#6-api-reference)
7. [Quy trình thực nghiệm](#7-quy-trình-thực-nghiệm)
8. [Bộ ảnh bằng chứng thực nghiệm](#8-bộ-ảnh-bằng-chứng-thực-nghiệm)
9. [Đánh giá kết quả và bài học](#9-đánh-giá-kết-quả-và-bài-học)
10. [Đề xuất cải tiến](#10-đề-xuất-cải-tiến)

---

## 🧩 1. Tổng quan dự án

### 📋 Mục tiêu:

Dự án thực hành **GenAI (ChatGPT, GitHub Copilot, OpenAI API)** để **refactor và tối ưu mã Python** theo quy trình kỹ thuật có thể lặp lại, đo đạc và so sánh.

**Bài toán cốt lõi:** Một Flask REST API tính khoảng cách (L1 Manhattan, L2 Euclidean) giữa hai ma trận. Hàm tính L2 cố ý viết bằng vòng lặp thủ công (nested loop) — đây là "code smell" dùng làm mục tiêu refactor.

### Quy trình thực nghiệm

```
Mã gốc (code smell) --> Thiết kế prompt --> Gửi cho AI --> Nhận kết quả refactor --> So sánh & đánh giá
```

### Ba chiến lược prompt được so sánh

| # | Chiến lược | File prompt | Mô tả |
|---|-----------|-------------|-------|
| 1 | **Baseline** | `refactor_prompt_baseline_chatgpt.txt` | Prompt tối giản: "Refactor the function" — làm mốc so sánh |
| 2 | **Performance-targeted** | `performance_refactoring_chatgpt.txt` | Chỉ rõ đoạn code cần sửa + thư viện bắt buộc (NumPy) |
| 3 | **Chain-of-Thought (CoT)** | `cot_chatgpt.txt` | Cung cấp cấu trúc hàm mới, yêu cầu AI điền implementation |

### Ba công cụ AI được so sánh

| Công cụ | Cách sử dụng | Ưu điểm |
|---------|-------------|---------|
| **ChatGPT** | Copy-paste prompt vào giao diện chat | Linh hoạt, giải thích chi tiết |
| **GitHub Copilot** | Dùng trực tiếp trong IDE (VS Code) | Tích hợp context dự án, gợi ý inline |
| **OpenAI API** | Gọi qua script Python tự động | Lặp lại được, scriptable, đổi model dễ |

---

## 2. Cấu trúc thư mục

```
Week5-AdvCodingGenAI/
│
├── .env                          # Biến môi trường (OPENAI_API_KEY) — KHÔNG commit
├── .gitignore                    # Loại trừ .env, node_modules, dist, build
├── README.md                     # File này — tài liệu tổng quan dự án
│
├── 2025 - Supercharged Coding with GenAI - Packt.pdf   # Sách tham khảo
├── docs/
│   └── Chapter 6 + 7.docx       # Tài liệu tổng hợp kiến thức chương 6 & 7
│
└── Lab_3122411109_TruongPhuKiet/
    └── lab10/                    # === THƯ MỤC CHÍNH CỦA BÀI THỰC HÀNH ===
        ├── app.py                # Flask API chính (endpoint /distances)
        ├── Dockerfile            # Container hóa ứng dụng (python:3.10-slim)
        ├── requirements.txt      # Dependencies: flask==3.1.0, pandas==2.2.3
        ├── README.md             # Hướng dẫn chạy ngắn gọn cho lab10
        ├── __pycache__/          # Python bytecode cache (auto-generated)
        │
        ├── prompts/              # Hệ thống prompt và script AI
        │   ├── refactor_prompt_baseline_chatgpt.txt      # Prompt baseline
        │   ├── performance_refactoring_chatgpt.txt       # Prompt performance
        │   ├── cot_chatgpt.txt                           # Prompt Chain-of-Thought
        │   ├── performance_refactoring_openai.py         # Script gọi OpenAI API
        │   ├── cot_copilot.py                            # Mẫu refactor từ Copilot
        │   └── __pycache__/                              # Python bytecode cache
        │
        └── image/                # Ảnh chụp bằng chứng thực nghiệm (13 ảnh)
            ├── prompt_cot.png
            ├── prompt_performance_refactoring.png
            ├── refactor_prompt_baseline.png
            ├── chatgpt_suggest_refactoring.png
            ├── result_refactoring_github_copilot.png
            ├── weak_refactoring_github_copilot.png
            ├── copilot_vectorize_refactor.png
            ├── Cot_refactoring_github_copilot.png
            ├── Cot_refactoring_implement_github_copilot.png
            ├── limitation_refactor_tool.png
            ├── rename_tool.png
            ├── output_performance_chatgpt.png
            └── output_performance_openai_api.png
```

---

## 3. Kiến trúc hệ thống

```
                         ┌─────────────────────────────────┐
                         │        Client (curl/Postman)     │
                         └──────────────┬──────────────────┘
                                        │ POST /distances
                                        │ JSON body
                                        ▼
                         ┌─────────────────────────────────┐
                         │     Flask API  (app.py:5000)     │
                         │                                  │
                         │  1. Parse JSON body              │
                         │  2. Kiểm tra dist_type           │
                         │     ├─ "L1" → NumPy vectorized   │
                         │     └─ "L2" → Nested loop (*)    │
                         │  3. Trả JSON {"distance": ...}   │
                         └─────────────────────────────────┘
                                        │
                         (*) Đây là đoạn code cần refactor
                                        │
              ┌─────────────────────────┼─────────────────────────┐
              ▼                         ▼                         ▼
   ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
   │ Prompt Baseline   │    │ Prompt Perf.      │    │ Prompt CoT       │
   │ (ChatGPT)        │    │ (ChatGPT/API)     │    │ (ChatGPT/Copilot)│
   │                   │    │                   │    │                   │
   │ "Refactor the     │    │ Chỉ rõ OLD lines  │    │ Cung cấp cấu trúc│
   │  function"        │    │ + LIBRARY: NumPy  │    │ hàm mới, AI điền │
   └──────────────────┘    └──────────────────┘    └──────────────────┘
              │                         │                         │
              ▼                         ▼                         ▼
        Kết quả refactor       Kết quả refactor        Kết quả refactor
        (ảnh minh chứng)       (ảnh + script output)   (ảnh + code mẫu)
```

---

## 4. Chi tiết từng thành phần

### 4.1 Flask API (`app.py`)

**Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab10/app.py`

```python
# Imports
import numpy as np
from flask import Flask, request, jsonify

# Endpoint duy nhất
POST /distances
```

**Luồng xử lý:**

| Bước | Hành động | Chi tiết |
|------|----------|---------|
| 1 | Parse JSON | `request.get_json()` lấy body |
| 2 | Đọc `distance` | Xác định loại khoảng cách: `"L1"` hoặc `"L2"` |
| 3a | Tính L1 (Manhattan) | `np.sum(np.abs(a - b))` — **đã vectorized** bằng NumPy |
| 3b | Tính L2 (Euclidean) | Vòng lặp 2 tầng thủ công — **chưa vectorized** (mục tiêu refactor) |
| 4 | Trả kết quả | `jsonify({"distance": dist})` |

**Đoạn code L2 trong `calculate_distance()`** — tính Euclidean bằng nested loop (mục tiêu refactor):

```python
elif dist_type == "L2":
    a = data.get("df1")
    b = data.get("df2")
    dist_2 = 0
    for i in range(len(a)):
        for j in range(len(a[i])):
            dist_2 += (a[i][j] - b[i][j]) ** 2
    dist = dist_2 ** 0.5
    return jsonify({"distance": dist})
```

> **Tại sao đoạn này là mục tiêu refactor?**
> - Vòng lặp Python thuần rất chậm với ma trận lớn.
> - NumPy có thể thay thế bằng một dòng: `np.sqrt(np.sum((a - b) ** 2))`.
> - Đây là ví dụ điển hình của vectorization — thay loop bằng phép toán ma trận.
> - Code L1 đã dùng NumPy vectorized (`np.sum(np.abs(a - b))`), nhưng L2 chưa — tạo sự không nhất quán.

---

### 4.2 Hệ thống Prompt

**Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab10/prompts/`

#### A) Baseline Prompt (`refactor_prompt_baseline_chatgpt.txt`)

```
CONTEXT: You are provided with a Python function enclosed with {{{ FUNCTION }}}.
TASK: Refactor the function.
FUNCTION: {{{ <toàn bộ code calculate_distance với shape check + else handler> }}}
REFACTORED:
```

- **Đặc điểm:** Không ràng buộc gì, để AI tự quyết cách refactor.
- **Mục đích:** Làm mốc so sánh (control group) — quan sát AI refactor ở mức nào khi prompt mơ hồ.
- **Phiên bản code trong prompt:** Sử dụng phiên bản `app.py` đã cải tiến với:
  - Kiểm tra `np.asarray(a).shape != np.asarray(b).shape` → trả lỗi `"Matrices must have the same shape"`
  - `else` handler trả lỗi `"Invalid distance type"`
  - L2 dùng `np.sqrt(dist)` thay vì `dist ** 0.5`

#### B) Performance Prompt (`performance_refactoring_chatgpt.txt`)

```
CONTEXT: You are provided with:
1. A Python function implementation enclosed with {{{ FUNCTION }}}
2. Lines to be refactored enclosed with {{{ OLD }}}
3. A library to be used in the new code enclosed with {{{ LIBRARY }}}
TASK: Return a new implementation for the old lines using the specified library.

FUNCTION: {{{ def get_euclidean_dist(a, b):
    print("Info: computing L2 distance...")
    dist_2 = 0
    for i in range(len(a)):
        for j in range(len(a[i])):
            dist_2 += (a[i][j] - b[i][j]) ** 2
    return np.sqrt(dist_2) }}}

OLD: {{{     dist_2 = 0
    for i in range(len(a)):
        for j in range(len(a[i])):
            dist_2 += (a[i][j] - b[i][j]) ** 2
    return np.sqrt(dist_2)  }}}

LIBRARY: {{{ NumPy }}}

REFACTORED CODE:
```

Ba vùng được tách rõ:
- **FUNCTION:** Hàm `get_euclidean_dist(a, b)` — ngữ cảnh đầy đủ bao gồm cả `print()` debug.
- **OLD:** Chính xác đoạn nested loop cần thay thế (không bao gồm `print()`).
- **LIBRARY:** `NumPy` — bắt buộc dùng thư viện này.

- **Đặc điểm:** Giới hạn phạm vi sửa, giảm nguy cơ AI sửa lan sang phần không liên quan.
- **Mục đích:** Dẫn hướng AI tập trung vectorize đúng đoạn chậm.

#### C) Chain-of-Thought Prompt (`cot_chatgpt.txt`)

```
CONTEXT: You are provided with 
1. Python function enclosed with {{{ FUNCTION }}} with calls to missing implementations. 
2. Old implementation enclosed with {{{ OLD }}} for reference. 
TASK: implement the missing functions. 

FUNCTION: {{{@app.route("/distances", methods=["POST"]) 
def calculate_distance(): 
    a, b, dist_type = parse_request_parameters(request) 
    dist_func = {"L1": get_manhattan_dist, "L2": get_euclidean_dist}.get(dist_type) 
    dist = dist_func(a, b) 
    return jsonify({"distance": dist})}}}

OLD: {{{ <toàn bộ code app.py gốc với shape check + else handler> }}}

CODE:
```

- **FUNCTION:** Một phiên bản mới của `calculate_distance` đã được tách thành các hàm con:
  - `parse_request_parameters(request)` — parse JSON → numpy arrays + dist_type
  - `get_manhattan_dist(a, b)` — tính L1
  - `get_euclidean_dist(a, b)` — tính L2
  - Dispatch bằng dict: `{"L1": get_manhattan_dist, "L2": get_euclidean_dist}.get(dist_type)`
- **OLD:** Code gốc monolithic (có shape check + else handler) để AI tham chiếu.

- **Đặc điểm:** Kiểm tra khả năng AI hiểu cấu trúc mới và điền implementation cho từng hàm con.
- **Mục đích:** Đánh giá AI trong việc tái cấu trúc chương trình (decomposition).

---

### 4.3 Script tự động hóa OpenAI API (`performance_refactoring_openai.py`)

**Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab10/prompts/performance_refactoring_openai.py`

**Luồng hoạt động:**

```
1. load_dotenv()           ← Nạp OPENAI_API_KEY từ .env
2. inspect.getsource()     ← Lấy source code hàm get_euclidean_distance tại runtime
3. get_user_prompt()       ← Sinh prompt động với vùng FUNCTION/LINES/LIBRARY
4. client.chat.completions.create()  ← Gọi model gpt-4o-mini
5. print(result)           ← In kết quả refactor ra console
```

**Chi tiết kỹ thuật:**

| Thành phần | Giá trị |
|-----------|---------|
| Model | `gpt-4o-mini` |
| System prompt | Mô tả 3 vùng (FUNCTION, OLD/LINES, LIBRARY) + yêu cầu refactor |
| User prompt | Được sinh tự động từ source code thật |
| Dependencies | `openai`, `python-dotenv`, `inspect` (stdlib) |

**Ý nghĩa:** Chuyển từ "chat thủ công" sang workflow tự động — dễ lặp lại khi thay prompt, đổi model, hoặc thay đoạn code khác.

---

### 4.4 Mẫu refactor Copilot (`cot_copilot.py`)

**Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab10/prompts/cot_copilot.py`

Đây là phiên bản `app.py` đã được refactor theo kiểu Chain-of-Thought, lấy cảm hứng/hỗ trợ từ GitHub Copilot:

```python
import numpy as np
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/distances", methods=["POST"]) 
def calculate_distance(): 
    a, b, dist_type = parse_request_parameters(request) 
    dist_func = {"L1": get_manhattan_dist, "L2": get_euclidean_dist}.get(dist_type) 
    dist = dist_func(a, b) 
    return jsonify({"distance": dist}) 

def parse_request_parameters(request): 
    data = request.get_json() 
    a = np.array(data.get("df1")) 
    b = np.array(data.get("df2")) 
    dist_type = data.get("distance") 
    return a, b, dist_type 

def get_manhattan_dist(a, b): 
    print("Info: computing L1 distance...") 
    return np.sum(np.abs(a - b)) 

def get_euclidean_dist(a, b): 
    print("Info: computing L2 distance...") 
    dist_2 = 0 
    for i in range(len(a)): 
        for j in range(len(a[i])): 
            dist_2 += (a[i][j] - b[i][j]) ** 2 
    return np.sqrt(dist_2)
```

**So sánh trước/sau refactor:**

| Tiêu chí | `app.py` gốc | `cot_copilot.py` |
|----------|--------------|-------------------|
| Cấu trúc | Monolithic — mọi logic trong 1 hàm | Tách 4 hàm riêng biệt |
| Dispatch | `if/elif` chain | Dict mapping `{"L1": func, "L2": func}` |
| Parse input | Lặp lại trong mỗi nhánh if | Tách riêng `parse_request_parameters` |
| Testability | Khó unit test | Mỗi hàm test độc lập được |
| L2 vectorized? | Chưa | Chưa (vẫn dùng loop) |
| Input type | List/array từ JSON | Chuyển sang `np.array` ngay khi parse |

---

## 5. Hướng dẫn cài đặt và chạy

### 5.1 Yêu cầu hệ thống

| Yêu cầu | Phiên bản |
|----------|----------|
| Python | >= 3.10 |
| pip | Đi kèm Python |
| Docker (tùy chọn) | >= 20.x |
| OpenAI API key (tùy chọn) | Để chạy script `performance_refactoring_openai.py` |

**Dependencies chính:**

| Package | Version | Mục đích |
|---------|---------|----------|
| flask | 3.1.0 | Web framework cho REST API |
| pandas | 2.2.3 | Xử lý dữ liệu (import trong app.py) |
| numpy | (cần cài thêm) | Vectorized tính toán khoảng cách |
| openai | (cần cài thêm) | Gọi OpenAI API cho script tự động |
| python-dotenv | (cần cài thêm) | Đọc biến môi trường từ .env |

### 5.2 Chạy Flask API local

```bash
# 1. Mở terminal tại thư mục lab10
cd Lab_3122411109_TruongPhuKiet/lab10

# 2. (Khuyến nghị) Tạo virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Cài dependencies
pip install -r requirements.txt

# 4. Chạy server
python app.py
```

Server sẽ chạy tại `http://127.0.0.1:5000` với `debug=True`.

**Gửi request kiểm tra:**

```bash
# Tính khoảng cách L1 (Manhattan)
curl -X POST http://127.0.0.1:5000/distances ^
  -H "Content-Type: application/json" ^
  -d "{\"distance\": \"L1\", \"df1\": [[1,2],[3,4]], \"df2\": [[2,0],[1,3]]}"

# Kết quả mong đợi: {"distance": 7.0}
```

```bash
# Tính khoảng cách L2 (Euclidean)
curl -X POST http://127.0.0.1:5000/distances ^
  -H "Content-Type: application/json" ^
  -d "{\"distance\": \"L2\", \"df1\": [[1,2],[3,4]], \"df2\": [[2,0],[1,3]]}"

# Kết quả mong đợi: {"distance": 3.872983346207417}
```

### 5.3 Chạy bằng Docker

```bash
# 1. Vào thư mục lab10
cd Lab_3122411109_TruongPhuKiet/lab10

# 2. Build Docker image
docker build -t distance-api .

# 3. Chạy container
docker run -p 5000:5000 distance-api

# 4. Gửi request giống mục 5.2
```

**Dockerfile sử dụng:**
- Base image: `python:3.10-slim`
- Expose port: `5000`
- Entrypoint: `python app.py`

### 5.4 Chạy script gọi OpenAI API

```bash
# 1. Tạo file .env tại thư mục gốc dự án (Week5-AdvCodingGenAI/)
# Nội dung:
# OPENAI_API_KEY=sk-your-api-key-here

# 2. Cài thêm dependencies (chưa có trong requirements.txt)
pip install openai python-dotenv numpy

# 3. Chạy script từ thư mục gốc dự án
python -m lab10.prompts.performance_refactoring_openai

# 4. Xem output "Explanation:" — đoạn code refactor do model gpt-4o-mini đề xuất
```

> **Lưu ý:** Script import `from lab10.app import get_euclidean_distance`, nên phải chạy từ thư mục `Lab_3122411109_TruongPhuKiet/` với cấu trúc package đúng, hoặc từ thư mục gốc nếu đã cấu hình `PYTHONPATH`.

---

## 6. API Reference

### `POST /distances`

Tính khoảng cách giữa hai ma trận.

**Request Body (JSON):**

```json
{
  "distance": "L1",
  "df1": [[1, 2], [3, 4]],
  "df2": [[2, 0], [1, 3]]
}
```

| Trường | Kiểu | Bắt buộc | Mô tả |
|--------|------|----------|-------|
| `distance` | `string` | Co | Loại khoảng cách: `"L1"` (Manhattan) hoặc `"L2"` (Euclidean) |
| `df1` | `number[][]` | Co | Ma trận đầu vào thứ nhất (2D array) |
| `df2` | `number[][]` | Co | Ma trận đầu vào thứ hai (2D array, cùng shape với df1) |

**Response (JSON):**

| Trường hợp | Status | Body |
|------------|--------|------|
| Thành công L1 | 200 | `{"distance": 7.0}` |
| Thành công L2 | 200 | `{"distance": 3.872983346207417}` |
| Loại distance không hợp lệ | 200 | Không có xử lý (code hiện tại trả `None`) |
| df1/df2 khác shape | 200 | Không có xử lý (code hiện tại sẽ lỗi runtime) |

> **Lưu ý:** Code `app.py` gốc chưa có input validation. Các prompt baseline và CoT sử dụng phiên bản cải tiến có shape check và error handler.

**Công thức toán:**

- **L1 (Manhattan):** `d = Sum |a[i][j] - b[i][j]|` cho mọi i, j
- **L2 (Euclidean):** `d = sqrt(Sum (a[i][j] - b[i][j])^2)` cho mọi i, j

---

## 7. Quy trình thực nghiệm

### Bước 1: Xác định "code smell"

Hàm tính L2 trong `app.py` dùng vòng lặp Python thuần — chậm, dài dòng, không tận dụng NumPy.

### Bước 2: Thiết kế 3 loại prompt

| Prompt | Mức độ cụ thể | File |
|--------|--------------|------|
| Baseline | Thấp — "Refactor the function" | `refactor_prompt_baseline_chatgpt.txt` |
| Performance | Cao — chỉ rõ OLD + LIBRARY | `performance_refactoring_chatgpt.txt` |
| CoT | Cao — cung cấp kiến trúc mới | `cot_chatgpt.txt` |

### Bước 3: Gửi prompt cho 3 công cụ AI

- **ChatGPT:** Paste prompt thủ công, chụp ảnh kết quả.
- **GitHub Copilot:** Mở file trong VS Code, dùng inline suggestion / chat.
- **OpenAI API:** Chạy script `performance_refactoring_openai.py` tự động.

### Bước 4: Thu thập kết quả

- Lưu ảnh chụp màn hình vào `image/`.
- Lưu code refactor mẫu vào `cot_copilot.py`.
- Ghi nhận output từ script API.

### Bước 5: So sánh và đánh giá

So sánh các tiêu chí: độ chính xác, mức vectorization, cấu trúc code, khả năng bảo trì.

---

## 8. Bộ ảnh bằng chứng thực nghiệm

**Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab10/image/`

### Nhóm 1: Thiết kế prompt

| Ảnh | Nội dung |
|-----|---------|
| `refactor_prompt_baseline.png` | Prompt baseline đưa vào ChatGPT |
| `prompt_performance_refactoring.png` | Prompt performance-targeted |
| `prompt_cot.png` | Prompt Chain-of-Thought |

### Nhóm 2: Kết quả refactor từ AI

| Ảnh | Nội dung |
|-----|---------|
| `chatgpt_suggest_refactoring.png` | ChatGPT đề xuất refactor |
| `result_refactoring_github_copilot.png` | Copilot refactor lần đầu |
| `weak_refactoring_github_copilot.png` | Copilot refactor yếu (không vectorize) |
| `copilot_vectorize_refactor.png` | Copilot refactor có vectorization |
| `Cot_refactoring_github_copilot.png` | Copilot refactor theo CoT |
| `Cot_refactoring_implement_github_copilot.png` | Copilot implement hàm thiếu |

### Nhóm 3: Giới hạn công cụ IDE

| Ảnh | Nội dung |
|-----|---------|
| `limitation_refactor_tool.png` | Hạn chế của công cụ refactor trong IDE |
| `rename_tool.png` | Công cụ rename/refactor tích hợp |

### Nhóm 4: Output script/API

| Ảnh | Nội dung |
|-----|---------|
| `output_performance_chatgpt.png` | Kết quả refactor từ ChatGPT |
| `output_performance_openai_api.png` | Kết quả từ script gọi OpenAI API |

---

## 9. Đánh giá kết quả và bài học

### Kết quả so sánh 3 chiến lược prompt

| Tiêu chí | Baseline | Performance | CoT |
|----------|----------|-------------|-----|
| Mức vectorization | Không ổn định | Cao (chỉ rõ NumPy) | Trung bình |
| Phạm vi sửa | Có thể sửa lan | Giới hạn chính xác | Theo cấu trúc mới |
| Chất lượng cấu trúc | Tùy model | Giữ nguyên cấu trúc | Cải thiện cấu trúc |
| Độ lặp lại | Thấp | Cao | Cao |

### Bài học chính

1. **Prompt càng cụ thể, kết quả càng ổn định.** Prompt performance (chỉ rõ OLD + LIBRARY) cho kết quả refactor nhất quán hơn prompt baseline.

2. **Tách hàm nhỏ giúp code dễ bảo trì.** Mô hình CoT (tách `parse_request_parameters`, `get_manhattan_dist`, `get_euclidean_dist`) làm code rõ ràng và dễ test hơn.

3. **AI không phải lúc nào cũng vectorize.** Ảnh `weak_refactoring_github_copilot.png` cho thấy Copilot đôi khi chỉ sửa nhẹ mà không thực sự tối ưu.

4. **Cần kết hợp đánh giá định tính và định lượng.** Code "trông đẹp" chưa chắc nhanh hơn — cần benchmark thực tế.

5. **Script hóa quy trình prompt cho khả năng lặp lại.** `performance_refactoring_openai.py` chứng minh việc tự động hóa prompt engineering là khả thi và hiệu quả.

### Điểm mạnh của dự án

- Có đủ chu trình: mã gốc -> prompt -> sinh refactor -> lưu bằng chứng.
- Có cả hai chế độ: tương tác trực tiếp (IDE/chat) và tự động hóa (script API).
- Bài toán đủ đơn giản để quan sát rõ, nhưng vẫn thực tế cho web service.

### Điểm hạn chế hiện tại

- Chưa có unit test / integration test cho endpoint.
- Chưa xử lý lỗi đầu vào (thiếu trường, shape không khớp, distance type không hợp lệ).
- `requirements.txt` thiếu `openai`, `python-dotenv` cho script API.
- Hàm L2 trong `cot_copilot.py` vẫn chưa được vectorize.

---

## 10. Đề xuất cải tiến

| # | Cải tiến | Mô tả |
|---|---------|-------|
| 1 | **Input validation** | Kiểm tra thiếu trường, shape df1/df2, distance type hợp lệ, trả HTTP 400 |
| 2 | **Unit test** | Viết pytest cho L1, L2, các ca lỗi, edge case (ma trận rỗng, 1 phần tử) |
| 3 | **Chuẩn hóa dependencies** | Bổ sung `openai`, `python-dotenv`, `numpy` vào requirements hoặc tách `requirements-dev.txt` |
| 4 | **Benchmark** | Đo thời gian L2 trước/sau vectorization với ma trận kích thước khác nhau |
| 5 | **Vectorize L2** | Thay nested loop bằng `np.sqrt(np.sum((a - b) ** 2))` |
| 6 | **Error handling** | Thêm try/except, HTTP status code phù hợp (400, 500) |
| 7 | **Logging** | Thay `print()` bằng `logging` module chuẩn |

---

## Kết luận

Dự án Week5-AdvCodingGenAI trình bày một quy trình thực nghiệm GenAI theo hướng kỹ sư phần mềm: lấy một API Python thực tế, thiết kế nhiều chiến lược prompt với mức độ cụ thể khác nhau, thử nghiệm trên 3 công cụ AI (ChatGPT, GitHub Copilot, OpenAI API), ghi nhận kết quả bằng script và ảnh chụp, rồi rút ra bài học cải tiến. Giá trị lớn nhất không nằm ở một đoạn code refactor đơn lẻ, mà ở **quy trình thực nghiệm có thể tái sử dụng** cho các bài toán code khác.
