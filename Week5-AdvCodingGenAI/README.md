# 🚀 Week5-AdvCodingGenAI: Hành Trình Thực Nghiệm GenAI Nâng Cao

> **👨‍🎓 Sinh viên:** Trương Phú Kiệt - **🎓 MSSV:** 3122411109  
> **📚 Môn học:** Seminar chuyên đề - **📅 Tuần 5:** Advanced Coding with GenAI  
> **🔄 Phạm vi:** Tổng hợp tài liệu và thực hành từ **Chapter 6 đến Chapter 11**, bao gồm đầy đủ `lab6` đến `lab11`.

---

## 📖 Mục lục nhanh

| 📌 Mục | 🎯 Nội dung |
|--------|-------------|
| [1. Tổng quan](#1-tổng-quan) | Toàn cảnh cụm thực nghiệm tuần 5 |
| [2. Cấu trúc thư mục](#2-cấu-trúc-thư-mục) | Cây thư mục và vai trò từng thành phần |
| [3. Tài liệu học tập](#3-tài-liệu-học-tập) | Hệ thống tài liệu Chapter 6-11 |
| [4. Tóm tắt các lab](#4-tóm-tắt-các-lab) | Bảng tổng hợp lab6 đến lab11 |
| [5. Chi tiết từng lab](#5-chi-tiết-từng-lab) | Mục tiêu, thành phần và hiện trạng từng lab |
| [6. Hướng dẫn chạy nhanh](#6-hướng-dẫn-chạy-nhanh) | Các lệnh chạy cơ bản cho từng lab |
| [7. Bộ ảnh bằng chứng](#7-bộ-ảnh-bằng-chứng) | 29 ảnh minh chứng thực nghiệm |
| [8. Đánh giá hiện trạng](#8-đánh-giá-hiện-trạng) | Điểm tốt, hạn chế và nhận xét khi review |
| [9. Đề xuất cải tiến](#9-đề-xuất-cải-tiến) | Hướng mở rộng và hoàn thiện tiếp theo |
| [10. Kết luận](#10-kết-luận) | Tổng kết giá trị của Week 5 |

---

## 1. Tổng quan

`Week5-AdvCodingGenAI/` hiện không còn chỉ là một bài thực hành refactor đơn lẻ, mà đã phát triển thành một **cụm thực nghiệm GenAI tương đối hoàn chỉnh** trong cùng một workspace.

Tuần 5 tập trung vào nhiều hướng ứng dụng quan trọng của GenAI trong lập trình:

- ✅ **Giải thích mã nguồn** và hỗ trợ hiểu code
- ✅ **Gỡ lỗi bằng prompt** và phân tích lỗi theo ngữ cảnh
- ✅ **Sinh mã theo nhiều chiến lược** khác nhau
- ✅ **So sánh các kỹ thuật prompting** như Baseline, CoT, Chaining
- ✅ **Refactor API Flask** bằng GenAI theo hướng tối ưu hóa
- ✅ **Chuẩn bị dữ liệu fine-tuning** và chuyển đổi dataset

### 🧭 Ba lớp nội dung chính của Week 5

| Lớp nội dung | Vai trò | Thành phần đại diện |
|-------------|---------|---------------------|
| **Lý thuyết** | Hệ thống hóa kiến thức từ sách | `docs/`, file PDF giáo trình |
| **Thực hành** | Triển khai bài lab theo từng chủ đề | `lab6` → `lab11` |
| **Minh chứng** | Lưu bằng chứng thực nghiệm trực quan | `lab9/image/`, `lab10/image/`, `lab11/image/` |

### 🎯 Mục tiêu xuyên suốt

Week 5 thể hiện cách tiếp cận GenAI theo hướng **kỹ sư phần mềm**:

- có bài toán cụ thể
- có prompt hoặc cấu trúc thực nghiệm rõ ràng
- có mã nguồn đầu vào và đầu ra
- có bằng chứng chụp màn hình
- có phần đối chiếu, đánh giá và rút kinh nghiệm

---

## 2. Cấu trúc thư mục

```text
Week5-AdvCodingGenAI/
│
├── .env
├── .gitignore
├── 2025 - Supercharged Coding with GenAI - Packt.pdf
├── README.md
│
├── docs/
│   ├── Báo-cáo-tổng-Chapter-6-11.docx
│   ├── Chapter 6 + 7.docx
│   ├── Chapter-8.docx
│   ├── Chapter-9.docx
│   ├── Chapter 10.docx
│   └── Chapter 11.docx
│
├── Lab_3122411109_TruongPhuKiet/
│   ├── lab6/
│   │   └── generate_statistical_text.ipynb
│   ├── lab7/
│   │   ├── app.py
│   │   ├── Dockerfile
│   │   ├── README.md
│   │   ├── requirements.txt
│   │   ├── prompts/
│   │   └── src/
│   ├── lab8/
│   │   └── code_samples/
│   ├── lab9/
│   │   ├── README.md
│   │   ├── lab91_baseline.py
│   │   ├── lab91_baseline_result.txt
│   │   ├── lab92_copilot_baseline.py
│   │   ├── lab93_cot.py
│   │   ├── lab94_naive_chaining.py
│   │   ├── lab95_selective_chaining.py
│   │   ├── lab96_comparison.py
│   │   └── image/
│   ├── lab10/
│   │   ├── app.py
│   │   ├── Dockerfile
│   │   ├── README.md
│   │   ├── requirements.txt
│   │   ├── prompts/
│   │   └── image/
│   └── lab11/
│       ├── convert.py
│       ├── data_gemini.json
│       ├── fine_tuning.jsonl
│       ├── train_json.jsonl
│       ├── lab11_base.py
│       ├── lab11_compare_base.py
│       ├── lab11_compare_fine-tuned.py
│       ├── lab11_fine-tuned.py
│       ├── lab11_strategy.py
│       └── image/
│
└── Supercharged-Coding-with-Gen-AI/
    ├── Appendix/
    ├── ch2/ ... ch15/
    ├── LICENSE
    ├── README.md
    └── requirements.txt
```

### 📌 Ý nghĩa từng khu vực

| Thành phần | Ý nghĩa |
|-----------|---------|
| `.env` | Lưu API key và biến môi trường phục vụ các script dùng OpenAI |
| `docs/` | Nơi lưu tài liệu học tập và báo cáo theo chapter |
| `Lab_3122411109_TruongPhuKiet/` | Không gian thực hành chính của toàn bộ tuần 5 |
| `Supercharged-Coding-with-Gen-AI/` | Mã nguồn tham khảo từ giáo trình gốc |

---

## 3. Tài liệu học tập

Hệ thống tài liệu trong tuần 5 không chỉ dừng ở phần ghi chú ngắn mà đã bao gồm cả báo cáo tổng hợp và tài liệu chi tiết theo từng nhóm nội dung.

| Tệp | Nội dung chính |
|-----|----------------|
| `docs/Báo-cáo-tổng-Chapter-6-11.docx` | Báo cáo tổng hợp toàn bộ nội dung học và thực hành của tuần 5 |
| `docs/Chapter 6 + 7.docx` | Explain code, debug code và các kỹ thuật hỗ trợ bằng GenAI |
| `docs/Chapter-8.docx` | Code generation strategies và cách tạo mã theo nhiều ngữ cảnh |
| `docs/Chapter-9.docx` | Prompting strategies: Baseline, CoT, Naive Chaining, Selective Chaining |
| `docs/Chapter 10.docx` | Refactoring workflow với GenAI, tập trung vào cải tiến mã nguồn |
| `docs/Chapter 11.docx` | Fine-tuning, dataset, so sánh đầu ra mô hình |
| `2025 - Supercharged Coding with GenAI - Packt.pdf` | Giáo trình gốc dùng để tham chiếu và đối chiếu nội dung |

---

## 4. Tóm tắt các lab

| 🧪 Lab | 🎯 Trọng tâm | 📁 Thành phần chính | 📝 Vai trò trong cụm tuần 5 |
|--------|-------------|--------------------|-----------------------------|
| **Lab6** | Statistical text generation | `generate_statistical_text.ipynb` | Làm quen quy trình tạo nội dung trong notebook |
| **Lab7** | Explain/debug + Flask API | `app.py`, `src/manhattan.py`, `prompts/`, `Dockerfile` | Kết hợp API thực tế với prompt giải thích và sửa lỗi |
| **Lab8** | Bộ mẫu code generation | `code_samples/` | Tạo nền tảng ví dụ cho các chiến lược sinh mã |
| **Lab9** | Prompting strategies | 6 script Python, 1 README, 8 ảnh | So sánh nhiều cách dùng prompt trên cùng một bài toán |
| **Lab10** | Refactor Flask API bằng GenAI | `app.py`, `prompts/`, `image/`, `Dockerfile` | Thực nghiệm refactor và tối ưu một đoạn mã có code smell |
| **Lab11** | Fine-tuning và so sánh mã nguồn | dataset `.jsonl`, `.json`, script compare, 8 ảnh | Minh họa bước chuẩn bị dữ liệu và đối chiếu đầu ra mô hình |

### 📊 Thống kê nhanh

| Chỉ số | Giá trị hiện có |
|--------|-----------------|
| **Số lab chính** | 6 |
| **Khoảng chapter bao phủ** | Chapter 6 đến Chapter 11 |
| **Số nhóm ảnh minh chứng** | 3 |
| **Tổng số ảnh** | 29 |
| **Lab có Docker** | 2 (`lab7`, `lab10`) |
| **Lab có dataset** | 1 nhóm chính (`lab11`) |

---

## 5. Chi tiết từng lab

### 5.1 📓 Lab6 - Statistical Text Generation

**📍 Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab6/`

Lab6 hiện gồm notebook `generate_statistical_text.ipynb`.

#### 🎯 Vai trò

- Là điểm khởi đầu nhẹ nhàng cho cụm tuần 5
- Làm quen với cách tổ chức workflow sinh nội dung trong notebook
- Tạo nền trước khi chuyển sang các bài có logic prompt phức tạp hơn

#### 📌 Nhận xét

Lab6 có quy mô nhỏ nhưng phù hợp để mở đầu chuỗi thực hành, nhất là khi đi từ môi trường notebook sang các bài có script, API và so sánh chiến lược sau này.

---

### 5.2 🧩 Lab7 - Explain, Debug và Flask API

**📍 Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab7/`

Lab7 kết hợp một API Flask đơn giản với các script prompt để giải thích mã, debug lỗi và phân tích triển khai Docker.

#### 🧱 Thành phần chính

| Tệp / thư mục | Vai trò |
|---------------|---------|
| `app.py` | Flask API cung cấp endpoint `POST /manhattan` |
| `src/manhattan.py` | Hàm tính Manhattan distance dùng `pandas` và `numpy` |
| `prompts/` | Chứa các script và prompt để explain/debug |
| `Dockerfile` | Dùng để đóng gói API thành container |
| `requirements.txt` | Khai báo dependency cơ bản của lab |

#### ⚙️ Luồng xử lý API

```text
Client gửi JSON -> Flask nhận request /manhattan -> chuyển df1/df2 thành DataFrame ->
gọi get_manhattan_distance() -> trả JSON {"distance": ...}
```

#### 🧪 Ví dụ request

```json
{
  "df1": [[1, 2], [3, 4]],
  "df2": [[2, 0], [1, 3]]
}
```

#### 🔍 Nhận xét khi review

- API đúng là đang nhận `df1` và `df2`.
- `src/manhattan.py` có hàm tính toán chính, nhưng vẫn còn đoạn mã phụ ở cuối file cần dọn dẹp nếu muốn sạch hơn.
- Lab7 phù hợp với mục tiêu explain/debug hơn là xây dựng API production-ready hoàn chỉnh.

---

### 5.3 🧠 Lab8 - Bộ mẫu Code Generation

**📍 Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab8/code_samples/`

Lab8 là nơi tập hợp các đoạn mã mẫu ngắn nhằm minh họa nhiều phong cách sinh mã và kiểm tra mã khác nhau.

#### 📦 Một số tệp tiêu biểu

- `template_based.txt`
- `few_shot_chatgpt.txt`
- `iterative_prompt.py`
- `chain_of_thought.py`
- `style_guide.py`
- `math_calculations.py`
- `openai_fibonacci.py`
- `distances.py`

#### 🎯 Mục đích

- tạo các ví dụ nhỏ, dễ quan sát
- thử nhiều kiểu prompting trong phạm vi hẹp
- làm bước đệm trước khi sang lab9 và lab10

#### 🔍 Nhận xét khi review

- Đây là bộ mẫu tham khảo tốt cho việc học chiến lược prompting.
- Một số file mang tính minh họa ý tưởng hơn là mã hoàn chỉnh để chạy production.
- Giá trị chính của lab8 nằm ở vai trò “sandbox” để thử chiến lược sinh mã.

---

### 5.4 🎯 Lab9 - Prompting Strategies

**📍 Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab9/`

Lab9 là phần có cấu trúc rõ ràng nhất về mặt chiến lược prompt. Mục tiêu chính là so sánh nhiều cách yêu cầu mô hình sinh hoặc hoàn thiện mã nguồn.

#### 🧩 Các script chính

| File | Vai trò |
|------|---------|
| `lab91_baseline.py` | Dùng một prompt đơn lẻ để sinh code |
| `lab92_copilot_baseline.py` | So sánh theo hướng GitHub Copilot trong IDE |
| `lab93_cot.py` | Sử dụng Chain-of-Thought |
| `lab94_naive_chaining.py` | Chaining nhiều bước không chọn lọc |
| `lab95_selective_chaining.py` | Chaining có chọn lọc, gộp bước liên quan |
| `lab96_comparison.py` | Chạy và tổng hợp kết quả giữa các chiến lược |

#### ✅ Điểm nổi bật thực tế từ mã nguồn

- `lab91_baseline.py` có **fallback** khi hết quota OpenAI, giúp demo dễ hơn.
- `lab95_selective_chaining.py` giảm số bước prompt bằng cách gộp những yêu cầu gần nhau.
- `lab96_comparison.py` thực tế đang so sánh **3 nhóm chính**: Baseline, CoT, Selective Chaining.

#### 📸 Minh chứng

Lab9 hiện có **8 ảnh** trong `lab9/image/`, phản ánh:

- baseline output
- copilot suggestion
- cot prompt
- naive chaining structure
- selective chaining workflow

#### 🔍 Nhận xét khi review

- README cũ từng mô tả thêm nhiều chỉ số định lượng cố định, nhưng các con số đó không được lưu trực tiếp trong repo.
- Bản cập nhật này chỉ giữ những gì có thể kiểm chứng từ file hiện có.
- Lab9 là phần thể hiện rõ nhất tư duy “thiết kế prompt có phương pháp”.

---

### 5.5 🔧 Lab10 - Refactor Flask Distance API với GenAI

**📍 Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab10/`

Lab10 là trọng tâm refactor của tuần 5. Bài toán xoay quanh một API Flask tính khoảng cách giữa hai ma trận, trong đó phần tính L2 được giữ ở trạng thái chưa tối ưu để làm mục tiêu cải tiến.

#### 🧱 Thành phần chính

| Tệp / thư mục | Vai trò |
|---------------|---------|
| `app.py` | Flask API chính với endpoint `POST /distances` |
| `prompts/` | Bộ prompt và script refactor bằng ChatGPT, Copilot, OpenAI API |
| `image/` | 13 ảnh minh chứng quá trình refactor |
| `Dockerfile` | Đóng gói ứng dụng vào container |
| `requirements.txt` | Dependency hiện có của lab |

#### ⚙️ API hiện tại hoạt động ra sao?

`app.py` đang nhận các trường:

- `distance`
- `df1`
- `df2`

Hai nhánh xử lý chính:

- **L1**: dùng `np.sum(np.abs(a - b))`
- **L2**: vẫn dùng nested loop thủ công

#### 🧪 Ví dụ request đúng với mã hiện tại

```json
{
  "distance": "L2",
  "df1": [[1, 2], [3, 4]],
  "df2": [[2, 0], [1, 3]]
}
```

#### 🐛 Code smell được chọn để refactor

```python
def get_euclidean_distance(a, b):
    dist_2 = 0
    for i in range(len(a)):
        for j in range(len(a[i])):
            dist_2 += (a[i][j] - b[i][j]) ** 2
    return dist_2 ** 0.5
```

Đây là một ví dụ điển hình của việc:

- dùng vòng lặp Python thuần cho bài toán ma trận
- bỏ lỡ lợi thế vectorization của NumPy
- tạo ra đoạn mã dài hơn và khó tối ưu hơn

#### 🧠 Bộ prompt đang có

- `refactor_prompt_baseline_chatgpt.txt`
- `performance_refactoring_chatgpt.txt`
- `cot_chatgpt.txt`
- `cot_copilot.py`
- `performance_refactoring_openai.py`

#### 🔍 Nhận xét khi review

- `lab10/app.py` hiện **chưa có input validation** đầy đủ.
- `requirements.txt` hiện mới có `pandas` và `flask`, chưa phản ánh hết dependency dùng trong script prompt.
- Hàm L2 trong mã chính **chưa được vectorize**.
- Một số mô tả cũ trong README trước đây không khớp với request thực tế của API; phần này đã được sửa lại đúng.

---

### 5.6 🎯 Lab11 - Fine-tuning và Model Comparison

**📍 Đường dẫn:** `Lab_3122411109_TruongPhuKiet/lab11/`

Lab11 xoay quanh hai hướng chính:

1. chuẩn bị và chuyển đổi dataset cho fine-tuning
2. quan sát các biến thể mã nguồn sinh ra hoặc được tổ chức lại theo các cách khác nhau

#### 📦 Các tệp dữ liệu

| File | Vai trò |
|------|---------|
| `fine_tuning.jsonl` | Dataset huấn luyện theo định dạng chat |
| `train_json.jsonl` | Bộ mẫu training bổ sung |
| `data_gemini.json` | Dataset đã chuyển đổi để dùng cho Gemini |
| `convert.py` | Script chuyển đổi dữ liệu |

#### 🧩 Các tệp mã nguồn so sánh

| File | Vai trò |
|------|---------|
| `lab11_base.py` | Phiên bản có type hints, docstring và kiểm tra lỗi rõ hơn |
| `lab11_fine-tuned.py` | Phiên bản ngắn gọn hơn |
| `lab11_compare_base.py` | Tách hàm phụ để tăng tính modular |
| `lab11_compare_fine-tuned.py` | Biến thể compare tương ứng |
| `lab11_strategy.py` | Hàm mẫu ngắn cho bài toán roots |

#### 📸 Minh chứng

Lab11 hiện có **8 ảnh** trong `lab11/image/`, bao gồm:

- cấu hình fine-tuning
- mô hình sẵn có
- prompt fine-tuned
- câu trả lời fine-tuned
- ảnh so sánh mô hình

#### 🔍 Nhận xét khi review

- Lab11 hiện phù hợp để mô tả **dataset, chuyển đổi dữ liệu và các phiên bản mã kết quả**.
- Repo chưa thể hiện đầy đủ một pipeline fine-tuning khép kín từ upload dataset đến job training và đánh giá tự động.
- Vì vậy, README mới chỉ mô tả đúng những gì có thể kiểm chứng từ file hiện có.

---

## 6. Hướng dẫn chạy nhanh

### 6.1 ⚙️ Chuẩn bị môi trường

```bash
cd "C:\Users\ADMIN\Desktop\Seminar chuyên đề\Week5-AdvCodingGenAI\Lab_3122411109_TruongPhuKiet"
python -m venv .venv
.venv\Scripts\activate
```

Nếu cần dùng OpenAI API:

```bash
set OPENAI_API_KEY=your_openai_api_key
```

Hoặc tạo file `.env` trong `Week5-AdvCodingGenAI/` nếu script có dùng `load_dotenv()`.

### 6.2 🧩 Chạy Lab7

```bash
cd lab7
pip install -r requirements.txt
python app.py
```

API mặc định: `http://127.0.0.1:5000/manhattan`

### 6.3 🧠 Chạy Lab9

```bash
cd lab9
pip install openai python-dotenv
python lab91_baseline.py
python lab95_selective_chaining.py
python lab96_comparison.py
```

### 6.4 🔧 Chạy Lab10

```bash
cd lab10
pip install -r requirements.txt
pip install numpy openai python-dotenv
python app.py
```

API mặc định: `http://127.0.0.1:5000/distances`

Nếu muốn chạy script OpenAI trong `lab10/prompts/`, nên đứng ở thư mục `Lab_3122411109_TruongPhuKiet/`:

```bash
pip install openai python-dotenv numpy
python -m lab10.prompts.performance_refactoring_openai
```

### 6.5 🎯 Chạy Lab11

```bash
cd lab11
python convert.py
python lab11_base.py
python lab11_compare_base.py
python lab11_compare_fine-tuned.py
```

### 6.6 🐳 Chạy với Docker

**Lab7**

```bash
cd lab7
docker build -t manhattan-distance-api .
docker run -p 5000:5000 manhattan-distance-api
```

**Lab10**

```bash
cd lab10
docker build -t distance-api .
docker run -p 5000:5000 distance-api
```

---

## 7. Bộ ảnh bằng chứng

### 📊 Số lượng ảnh hiện có

| Lab | Số ảnh | Thư mục |
|-----|--------|---------|
| `lab9` | 8 | `Lab_3122411109_TruongPhuKiet/lab9/image/` |
| `lab10` | 13 | `Lab_3122411109_TruongPhuKiet/lab10/image/` |
| `lab11` | 8 | `Lab_3122411109_TruongPhuKiet/lab11/image/` |

**Tổng cộng: 29 ảnh**

### 🖼️ Một số ảnh tiêu biểu

- `lab9/image/01_baseline_output_sample.png`
- `lab9/image/03_cot_system_prompt.png`
- `lab9/image/05_selective_chaining_merged_prompts.png`
- `lab10/image/refactor_prompt_baseline.png`
- `lab10/image/prompt_performance_refactoring.png`
- `lab10/image/copilot_vectorize_refactor.png`
- `lab10/image/output_performance_openai_api.png`
- `lab11/image/lab11_available-model.png`
- `lab11/image/lab11_fine-tuned-answer.png`
- `lab11/image/lab11_comparison-model.png`

### 🎯 Vai trò của bộ ảnh

- minh họa quá trình thực nghiệm
- tăng tính thuyết phục cho báo cáo
- giúp người đọc hình dung rõ luồng làm việc
- hỗ trợ tái hiện lại các bước đã thực hiện

---

## 8. Đánh giá hiện trạng

### 8.1 ✅ Điểm tốt

- Nội dung tuần 5 có phạm vi rộng và bám sát chủ đề GenAI trong lập trình.
- Có đủ cả lý thuyết, thực hành và minh chứng trực quan.
- Lab9 và Lab10 thể hiện rõ tư duy thiết kế prompt và refactor có mục tiêu.
- Lab11 đã có dataset và script chuyển đổi dữ liệu, tạo nền cho phần fine-tuning.
- Cấu trúc thư mục khá rõ ràng, dễ theo dõi tiến trình học tập.

### 8.2 ⚠️ Hạn chế phát hiện khi review

- README cũ có lặp tiêu đề và lặp section nhiều lần.
- Một số mô tả trước đây không khớp hoàn toàn với mã thực tế trong repo.
- Có các nhận định định lượng chưa có file benchmark hoặc log đi kèm để kiểm chứng.
- `requirements.txt` của `lab10` chưa phản ánh đủ dependency thực tế cho toàn bộ scripts.
- Một số lab còn thiếu test tự động và validation đầu vào.

### 8.3 💡 Nhận xét tổng quát

Week 5 có chất lượng tốt ở khía cạnh **học tập và thực nghiệm**, đặc biệt là khả năng kết nối giữa tài liệu, mã nguồn và bằng chứng. Tuy nhiên, để nâng lên mức “đóng gói hoàn chỉnh”, vẫn cần thêm các phần về test, benchmark, dependency và chuẩn hóa tài liệu giữa các lab.

---

## 9. Đề xuất cải tiến

1. Bổ sung `numpy`, `openai`, `python-dotenv` vào `lab10/requirements.txt` hoặc tách file requirements riêng cho phần script.
2. Viết thêm test cho `lab7`, `lab10` và các hàm chính trong `lab11`.
3. Chuẩn hóa README con cho `lab6`, `lab8` và `lab11` để đồng đều với `lab9` và `lab10`.
4. Thêm input validation cho API ở `lab7/app.py` và `lab10/app.py`.
5. Nếu cần báo cáo định lượng, nên lưu thêm file benchmark hoặc output JSON để đối chiếu rõ ràng.

---

## 10. Kết luận

Week5-AdvCodingGenAI hiện là một **cụm thực hành GenAI tương đối đầy đủ** trong học phần Seminar chuyên đề. Nội dung đã mở rộng từ explain/debug và refactor sang code generation, prompting strategies và dataset fine-tuning. Phiên bản README này được chỉnh lại để:

- viết bằng tiếng Việt hoàn chỉnh hơn
- trình bày rõ ràng, đẹp mắt và đồng bộ
- bám sát đúng cấu trúc thư mục và hiện trạng mã nguồn thực tế
- loại bỏ các chi tiết chưa được kiểm chứng trong repo

Nhờ đó, README không chỉ đóng vai trò mô tả thư mục, mà còn trở thành **tài liệu tổng quan đáng tin cậy** cho toàn bộ tuần 5.
