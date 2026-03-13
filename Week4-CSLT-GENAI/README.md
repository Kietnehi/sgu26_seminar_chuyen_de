
# 🚀 Week 4 - CSLT GENAI: Seminar Repository

**Chuyên đề Công nghệ Phần mềm & Generative AI**  
Trường Đại học Sài Gòn - Lớp DCT122C3   
Giảng viên: TS. Đỗ Như Tài
## 📋 Tổng quan

Kho Week 4 tổng hợp đầy đủ phần thực hành chuyên sâu về lập trình với **Generative AI** trong môn chuyên đề. Dựa trên giáo trình *Supercharged Coding with Gen-AI*, nội dung được thiết kế theo hướng ứng dụng thực tế, giúp người học không chỉ hiểu lý thuyết mà còn có được kỹ năng vận dụng ngay vào dự án thực tế. Các công cụ chính được làm việc bao gồm OpenAI API (cho các mô hình như gpt-4o-mini, gpt-3.5-turbo) và GitHub Copilot (tích hợp sâu vào VS Code và PyCharm). Qua từng lab, sinh viên sẽ trải nghiệm toàn bộ vòng đời phát triển phần mềm được hỗ trợ bởi AI: từ viết code mới, tối ưu code cũ, đến gỡ lỗi, viết tài liệu và kiểm thử.

- 🔌 Gọi **OpenAI API** qua Python SDK  
- 🎯 Thiết kế **prompt có cấu trúc** theo mô hình 5S  
- ⚡ Sử dụng **GitHub Copilot** hiệu quả trong IDE  
- ✅ Đánh giá chất lượng đầu ra qua **kiểm thử tự động**


---

## 🎯 Mục tiêu học phần

| Khía cạnh | Mô tả |
| :--- | :--- |
| **Học phần** | Seminar chuyên đề (Công nghệ thông tin) |
| **Lớp** | DCT122C3 |
| **Giảng viên** | TS. Đỗ Như Tài |
| **Sinh viên** | Trương Phú Kiệt - 3122411109 |
| **Chủ đề** | Ứng dụng GenAI vào quy trình phát triển phần mềm hiện đại |
| **Hướng tiếp cận** | Học theo lab, có minh họa đầu ra thực tế, kết hợp báo cáo và mã nguồn tham chiếu |
| **Mục tiêu cuối** | Nắm Prompt Engineering và AI Pair Programming đủ để áp dụng trong dự án thật |

### 🎯 Mục tiêu cụ thể

1. **OpenAI API Mastery**  
   - Hiểu luồng request/response, token usage, chi phí.  
   - Điều chỉnh `temperature`, `n`, `max_tokens` cho từng tình huống.

2. **GitHub Copilot Workflow**  
   - Tăng tốc coding, đọc hiểu code cũ, sửa lỗi, sinh unit tests.  
   - Làm chủ phím tắt, Inline Chat, slash commands.

3. **Prompt Engineering (5S)**  
   - Viết prompt ổn định, rõ ràng, giảm sai lệch đầu ra.  
   - Áp dụng Structured, Surrounding, Single-task, Specific, Short.

4. **Bảo mật & Quy trình**  
   - Quản lý secrets, environment variables.  
   - Tuân thủ quy tắc bảo mật mã nguồn.

### 📤 Kết quả đầu ra mong đợi

- ✅ Tự xây dựng script Python gọi OpenAI API cho coding assistant.  
- ✅ Đánh giá chất lượng output bằng tiêu chí rõ ràng và test case cụ thể.  
- ✅ Có bộ tài liệu seminar hoàn chỉnh: báo cáo chương, báo cáo tổng, slide.

---

## 📁 Cấu trúc thư mục

### 🗂️ Cây thư mục tổng thể

```text
Week4-CSLT-GENAI/
├── .env
├── .gitignore
├── 2025 - Supercharged Coding with GenAI - Packt.pdf
├── docs/
│   ├── Bao cao tong.docx
│   ├── Chapter 1, 2.docx
│   ├── Chapter 3.docx
│   ├── Chapter 4.docx
│   ├── Chapter 5.docx
│   └── slideGenAI.pdf
├── Lab_3122411109_TruongPhuKiet/
│   ├── lab2/
│   ├── lab3/
│   ├── lab4/
│   └── lab5/
├── README.md
└── Supercharged-Coding-with-Gen-AI/
    ├── ch2 ... ch15
    ├── Appendix/
    ├── requirements.txt
    └── README.md
```

Cấu trúc này được tổ chức rõ ràng thành ba khối chính: (1) thư mục `Lab_3122411109_TruongPhuKiet` chứa các bài thực hành cá nhân, (2) thư mục `Supercharged-Coding-with-Gen-AI` lưu mã nguồn tham khảo từ sách theo từng chương, và (3) thư mục `docs` chứa toàn bộ tài liệu báo cáo và slide trình bày. Việc phân tách như vậy giúp dễ dàng quản lý, tìm kiếm và mở rộng sau này.

### 🛠️ Phần 1: Thực hành cá nhân

<div align="center">

| Lab | Chủ đề | File chính | Mục tiêu |
| :--- | :--- | :--- | :--- |
| **Lab 2** | OpenAI API Fundamentals | `lab21.py`, `lab22.py`, `lab22_multiple.py`, `lab23.py` | Gọi API, phân tích token, tinh chỉnh tham số |
| **Lab 3** | GitHub Copilot Workflow | `lab31.py`, `lab32.py`, `lab33.py`, `lab33.ipynb` | Completion, Chat, Inline editing, phím tắt |
| **Lab 4** | Prompting Best Practices | `lab41.txt`, `lab42.py`, `lab42.txt` | Áp dụng 5S, so sánh prompt mơ hồ vs có cấu trúc |
| **Lab 5** | Advanced Prompting & Automation | `lab51.py`, `lab52.py`, `lab52.txt` | Trích source bằng `inspect`, sinh docstring, xử lý bug |

</div>

> 💡 Mỗi lab đều có thư mục `image/` lưu screenshot đầu ra và file `README.md` mô tả chi tiết.

### 📚 Phần 2: Mã nguồn tham khảo (theo sách)

Thư mục `Supercharged-Coding-with-Gen-AI` cung cấp một kho mã nguồn phong phú, được tổ chức theo từng chương của giáo trình. Đây là nguồn tham chiếu quan trọng, cho phép người học so sánh giải pháp của bản thân với các cách tiếp cận đã được tác giả trình bày. Các chương từ 2 đến 5 tập trung vào nền tảng: OpenAI API, GitHub Copilot, Prompt Structure và Prompting nâng cao. Từ chương 6 trở đi, nội dung đi sâu vào các chủ đề thực chiến như Docker, Flask, fine-tuning, profiling, testing và refactoring. Mỗi chương thường bao gồm thư mục `labs/` (bài tập), `solutions/` (giải pháp mẫu), `code_samples/` (mã ví dụ) và đôi khi có `prompts/` (bộ prompt dùng trong lab).

<div align="center">

| Chương | Chủ đề chính | Ghi chú |
| :--- | :--- | :--- |
| ch2 | OpenAI API cơ bản | Labs & solutions đầy đủ |
| ch3 | GitHub Copilot trong IDE & notebook | Có file `.ipynb` demo |
| ch4 | Prompt structure & chuẩn hóa | Code samples & solutions |
| ch5 | Prompting nâng cao (inspect, singleton) | Ví dụ thực hành trực tiếp |
| ch6 | Notebook sinh statistical text | Demo tạo nội dung |
| ch7 | Flask + Docker + debug prompts | App, Dockerfile, requirements |
| ch8 | Prompt patterns (few-shot, CoT) | Kỹ thuật prompt nâng cao |
| ch9 | Chaining & chain-of-thought | So sánh chiến lược |
| ch10 | Performance refactoring | App & prompts tối ưu |
| ch11 | Fine-tuning pipeline | Script `build_finetune.py` |
| ch12 | Refactor API & docstring review | Clean code |
| ch13 | Unit testing & data-driven testing | Nhiều biến thể test |
| ch14 | Runtime & space profiling | Script đo đạc chi tiết |
| ch15 | Decorators, style guide, fine-tune mở rộng | Phần nâng cao cuối khóa |

</div>

### 📄 Phần 3: Tài liệu báo cáo

Thư mục `docs` lưu trữ toàn bộ tài liệu báo cáo và slide thuyết trình được chuẩn bị cho seminar. Các file `.docx` như `Bao cao tong.docx` và `Chapter 1-5.docx` cung cấp phân tích chi tiết từng chương, kết hợp lý thuyết từ sách với kết quả thực hành thực tế. File `slideGenAI.pdf` là bản slide dùng cho thuyết trình, được thiết kế ngắn gọn, trực quan, nhấn mạnh các điểm chính và hình ảnh minh họa từ các lab. Bản PDF sách (`2025 - Supercharged Coding with GenAI - Packt.pdf`) đóng vai trò tài liệu tham chiếu chính thức, giúp đối chiếu nội dung khi cần.

<div align="center">

| Tệp | Mô tả |
| :--- | :--- |
| `docs/Bao cao tong.docx` | Tổng hợp toàn bộ seminar |
| `docs/Chapter 1-5.docx` | Ghi chép & phân tích từng chương |
| `docs/slideGenAI.pdf` | Slide thuyết trình |
| `2025 - Supercharged Coding with GenAI - Packt.pdf` | Sách tham chiếu |

</div>

---

## 🧪 Chi tiết các bài Lab thực hành

### 🔹 Lab 2: OpenAI API Fundamentals

<div align="center">

| Khía cạnh | Nội dung |
| :--- | :--- |
| **Mục tiêu** | Gọi API, phân tích token, tinh chỉnh tham số sinh |
| **File chính** | `lab21.py`, `lab22.py`, `lab22_multiple.py`, `lab23.py` |
| **Kỹ năng đạt được** | Đọc response, đánh giá `temperature`/`n`, tổ chức prompt hiệu quả |

</div>

**Giới thiệu chi tiết:**

Lab 2 là nền tảng đầu tiên giúp người học làm quen với OpenAI API. Thông qua các bài tập, sinh viên sẽ hiểu cách khởi tạo client, gửi request và xử lý response. Các khái niệm token, pricing và rate limits được minh họa qua thực tế, giúp tính toán chi phí cho từng lần gọi. Các tham số như `temperature` (mức độ sáng tạo), `max_tokens` (giới hạn độ dài) và `n` (số kết quả) được thử nghiệm để thấy tác động đến chất lượng output. Lab 23 hướng đến ứng dụng thực tế: sử dụng API để hỗ trợ code completion, tức là gợi ý hoàn thành đoạn mã dựa trên chữ ký hàm.

**Tóm tắt kịch bản:**

- `lab21.py`: Kết nối cơ bản, in kết quả và token usage.
- `lab22.py`: Điều chỉnh `temperature` và `max_tokens`.
- `lab22_multiple.py`: Sinh nhiều kết quả (`n=3`) để so sánh.
- `lab23.py`: Code completion với lead-in cue.

---

### 🔹 Lab 3: GitHub Copilot Workflow

<div align="center">

| Khía cạnh | Nội dung |
| :--- | :--- |
| **Mục tiêu** | Làm chủ completion, chat, inline editing, phím tắt |
| **File chính** | `lab31.py`, `lab32.py`, `lab33.py`, `lab33.ipynb` |
| **Kỹ năng đạt được** | Viết code nhanh, kiểm soát logic, review AI output |

</div>

**Giới thiệu chi tiết:**

Lab 3 tập trung vào việc sử dụng GitHub Copilot như một trợ lý lập trình hàng ngày. Sinh viên sẽ làm việc với ba chế độ chính: (1) Completion – gợi ý code tự động khi gõ, (2) Chat – hỏi đáp về code, (3) Inline editing – chỉnh sửa trực tiếp trong file. Các phím tắt như `Tab` (chấp nhận), `Alt+]/[` (chuyển gợi ý), `Ctrl+I` (mở Inline Chat) được luyện tập để tăng tốc độ làm việc. Các lệnh slash như `/explain` (giải thích code) và `/fix` (đề xuất sửa lỗi) được áp dụng trên cả script và notebook.

**Tóm tắt kịch bản:**

- `lab31.py`: Viết code với gợi ý tự động.
- `lab32.py`: Duyệt nhiều suggestion.
- `lab33.py` & `.ipynb`: Dùng `/explain`, `/fix`.

---

### 🔹 Lab 4: Prompting Best Practices

<div align="center">

| Khía cạnh | Nội dung |
| :--- | :--- |
| **Mục tiêu** | Áp dụng 5S, so sánh prompt mơ hồ vs có cấu trúc |
| **File chính** | `lab41.txt`, `lab42.py`, `lab42.txt` |
| **Kỹ năng đạt được** | Viết prompt tái sử dụng, giảm lan man, tăng nhất quán |

</div>

**Giới thiệu chi tiết:**

Lab 4 giới thiệu mô hình 5S (Structured, Surrounding, Single-task, Specific, Short) như một framework để thiết kế prompt chất lượng cao. Sinh viên sẽ viết hai phiên bản prompt cho cùng một tác vụ: một prompt mơ hồ và một prompt có cấu trúc theo 5S. Sau đó, so sánh output để thấy rõ sự cải thiện về độ chính xác, tính nhất quán và mức độ liên quan. Đây là kỹ năng then chốt để làm chủ bất kỳ công cụ AI nào trong lập trình.

**Tóm tắt kịch bản:**

- `lab41.txt`: Bộ prompt mẫu.
- `lab42.py`: Thực nghiệm vào workflow.
- `lab42.txt`: Đối chiếu output.

---

### 🔹 Lab 5: Advanced Prompting & Automation

<div align="center">

| Khía cạnh | Nội dung |
| :--- | :--- |
| **Mục tiêu** | Trích source bằng `inspect`, sinh docstring, xử lý bug |
| **File chính** | `lab51.py`, `lab52.py`, `lab52.txt` |
| **Kỹ năng đạt được** | Tự động hóa bảo trì, kết hợp prompt + test, xây tool nội bộ |

</div>

**Giới thiệu chi tiết:**

Lab 5 nâng cao prompt engineering bằng cách tích hợp với các thư viện Python như `inspect`. Sinh viên học cách trích xuất mã nguồn của một hàm động (dùng `inspect.getsource()`) và đưa vào prompt để yêu cầu AI sinh docstring chuẩn Google. Ngoài ra, lab còn hướng dẫn quy trình gỡ lỗi: viết unit test phát hiện lỗi, dùng Copilot `/explain` để hiểu nguyên nhân, rồi `/fix` để sửa đúng vị trí. Đây là kỹ thuật tự động hóa mạnh mẽ cho các dự án thực tế.

**Tóm tắt kịch bản:**

- `lab51.py`: Trích source, sinh docstring.
- `lab52.py`: Xử lý lỗi Singleton với test và `/fix`.
- `lab52.txt`: Nhật ký kết quả.

---

## 🎯 Prompt Engineering: Mô hình 5S

<div align="center">

| Yếu tố | Giải thích | Ví dụ áp dụng |
| :--- | :--- | :--- |
| **S1 - Structured** | Tách rõ context, task, data, completion | Dùng nhãn `CONTEXT:`, `TASK:`, `DATA:`, `COMPLETION:` |
| **S2 - Surrounding** | Cung cấp bối cảnh vai trò & ràng buộc | "Bạn là senior Python dev. Chỉ dùng thư viện chuẩn." |
| **S3 - Single-task** | Mỗi prompt chỉ một nhiệm vụ | Không gộp "giải thích" + "sửa lỗi" chung một prompt |
| **S4 - Specific** | Chỉ dẫn định lượng, cụ thể | "Trả về tối đa 5 dòng code", "Dùng list comprehension" |
| **S5 - Short** | Ngắn gọn, không chữ thừa | Loại bỏ lời dẫn văn hoa, tập trung từ khóa hành động |

</div>

**Giới thiệu chi tiết:**

Mô hình 5S là framework thiết kế prompt được phát triển dựa trên kinh nghiệm thực tế khi làm việc với LLM cho lập trình. Khi áp dụng đầy đủ, prompt sẽ trở nên rõ ràng, dễ hiểu và cho kết quả ổn định. Cụ thể:

- **Structured**: Phân chia prompt thành các phần riêng biệt: bối cảnh (context), nhiệm vụ (task), dữ liệu đầu vào (data) và định dạng đầu ra mong muốn (completion). Việc này giúp mô hình hiểu đúng cấu trúc yêu cầu.
- **Surrounding**: Cung cấp thông tin vai trò (ví dụ: "Bạn là một kỹ sư phần mềm") và các ràng buộc kỹ thuật ("Chỉ dùng thư viện chuẩn Python").
- **Single-task**: Mỗi prompt nên chỉ yêu cầu một việc duy nhất. Tránh hỏi "Giải thích và sửa lỗi" cùng lúc vì mô hình có thể bị phân tâm.
- **Specific**: Đưa ra chỉ dẫn cụ thể, định lượng ("Trả về tối đa 5 dòng", "Dùng list comprehension") thay vì từ ngữ mơ hồ như "tối ưu hóa".
- **Short**: Loại bỏ các từ thừa, lời dẫn văn hoa, giữ prompt ngắn gọn để giảm nhiễu ngữ cảnh.

**Lợi ích khi áp dụng 5S:**

- ✅ Độ chính xác output tăng đáng kể  
- ✅ Giảm hiện tượng AI lan man hoặc trả lời lệch trọng tâm  
- ✅ Prompt dễ tái sử dụng và bảo trì  
| **IDE** | VS Code hoặc PyCharm (có cài GitHub Copilot) |
| **Môi trường ảo** | Khuyến nghị dùng `venv` |

</div>

**Giới thiệu chi tiết:**

Để chạy các lab, bạn cần cài đặt Python 3.10 trở lên và có tài khoản OpenAI với API key. Nên tạo môi trường ảo (`venv`) để cách ly dependencies. Cài đặt các thư viện cần thiết: `openai` (client), `python-dotenv` (quản lý biến môi trường), `pandas` (xử lý dữ liệu), `pytest` (kiểm thử). Sau khi cài đặt, tạo file `.env` và đặt `OPENAI_API_KEY` vào đó. Trong code, dùng `load_dotenv()` để nạp key.

### 📦 Cài đặt nhanh

```bash
pip install openai python-dotenv pandas pytest
```

### 🔐 Khai báo biến môi trường

1. Tạo file `.env` tại thư mục `Week4-CSLT-GENAI`:

```env
OPENAI_API_KEY=your_secret_key_here
```

2. Trong code Python, load biến môi trường:

```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
```

### ▶️ Chạy thử từng lab

**Lab 2:**

```bash
cd Week4-CSLT-GENAI/Lab_3122411109_TruongPhuKiet/lab2
python lab21.py
python lab22.py
python lab22_multiple.py
python lab23.py
```

**Lab 3, 4, 5:**

```bash
cd ../lab3 && python lab31.py && python lab32.py && python lab33.py
cd ../lab4 && python lab42.py
cd ../lab5 && python lab51.py && python lab52.py
```

---

## 🔒 Bảo mật & Quy tắc làm việc an toàn

<div align="center">

| Quy tắc | Lý do |
| :--- | :--- |
| ❌ Không hardcode API key vào file `.py` | Ngăn rò rỉ secrets khi chia sẻ code |
| ❌ Không commit `.env` lên remote | Giữ bí mật thông tin xác thực |
| ✅ Kiểm tra `.gitignore` trước khi push | Đảm bảo không spilling secrets |
| ✅ Che thông tin nhạy cảm trong screenshot | Bảo vệ tài khoản và dữ liệu |
| ✅ Review AI output trước khi merge | Tránh lỗi logic, bảo mật, chất lượng code |

</div>

**Giới thiệu chi tiết:**

Khi làm việc với AI và API keys, bảo mật là yếu tố tối quan trọng. Hardcoding API key vào source code có thể dẫn đến rò rỉ nếu code được public hoặc chia sẻ. File `.env` phải được thêm vào `.gitignore` để tránh commit. Trước khi push, luôn kiểm tra xem có vô tình thêm file nhạy cảm không. Khi chụp màn hình để báo cáo, cần che đi API key và thông tin cá nhân. Cuối cùng, output từ AI không phải lúc nào cũng đúng; cần review kỹ trước khi đưa vào production để tránh lỗi logic hoặc lỗ hổng bảo mật.

---

## 📊 Tiêu chí đánh giá seminar

<div align="center">

| Tiêu chí | Trọng số | Mô tả |
| :--- | :--- | :--- |
| **Đúng kỹ thuật** | 40% | Chạy được mã, đúng mục tiêu lab, output hợp lý |
| **Chất lượng prompt** | 25% | Prompt rõ ràng, có cấu trúc, tái lập được kết quả |
| **Chất lượng code** | 20% | Mã sạch, dễ đọc, có tổ chức, có giải thích |
| **Trình bày báo cáo** | 15% | Ảnh minh họa, so sánh trước/sau, bài học rút ra |

</div>

**Giới thiệu chi tiết:**

Đánh giá seminar dựa trên bốn tiêu chí chính. "Đúng kỹ thuật" kiểm tra khả năng chạy mã và đạt mục tiêu từng lab. "Chất lượng prompt" đánh giá mức độ rõ ràng, cấu trúc và khả năng tái lập của prompt. "Chất lượng code" xem xét tính sạch, dễ đọc và tổ chức. "Trình bày báo cáo" đánh giá phần hình ảnh minh họa, so sánh trước/sau và khả năng rút ra bài học.

---

<div align="center">

| Lab | Thư mục ảnh |
| :--- | :--- |
| **Lab 2** | `Lab_3122411109_TruongPhuKiet/lab2/image/` |
| **Lab 3** | `Lab_3122411109_TruongPhuKiet/lab3/image/` |
| **Lab 4** | `Lab_3122411109_TruongPhuKiet/lab4/image/` |
| **Lab 5** | `Lab_3122411109_TruongPhuKiet/lab5/image/` |

</div>

**Giới thiệu chi tiết:**

Mỗi lab đều lưu trữ các ảnh chụp màn hình đầu ra trong thư mục `image/`. Các ảnh này bao gồm: kết quả gọi API, token usage, pricing, giao diện API key, output của các lần chạy với tham số khác nhau, gợi ý code từ Copilot, hình ảnh explain/fix, và các biến thể prompt. Khi báo cáo, sinh viên có thể tham chiếu đến các ảnh này để minh họa cho phân tích của mình.

---

## 🗺️ Lộ trình học đề xuất

1. **Nền tảng** – Lab 2 → Lab 3 → Lab 4 → Lab 5  
   Xây dựng từ API cơ bản đến automation với Copilot.

2. **Đối chiếu** – So sánh lab cá nhân với `Supercharged-Coding-with-Gen-AI/ch2`–`ch5/solutions`.

3. **Luyện tập prompt** – Thử lại 5S, ghi lại output, đánh giá độ ổn định.

4. **Mở rộng** – Khám phá `ch7`–`ch15` cho các bài toán thực chiến.

**Giới thiệu chi tiết:**

Lộ trình được thiết kế để người học tiến dần từ nền tảng đến nâng cao. Bắt đầu với Lab 2 (OpenAI API) và Lab 3 (Copilot) để làm chủ công cụ. Sau đó, Lab 4 và Lab 5 dạy cách thiết kế prompt hiệu quả và tự động hóa. Khi đã vững, có thể mở rộng sang các chương sau trong `Supercharged-Coding-with-Gen-AI` để học thêm về testing, profiling, fine-tuning và refactoring.

---

## 📚 Tài liệu tham khảo

<div align="center">

| Loại | Đường dẫn |
| :--- | :--- |
| **Sách** | `2025 - Supercharged Coding with GenAI - Packt.pdf` |
| **Báo cáo chi tiết** | `docs/` |
| **Mã nguồn gốc** | `Supercharged-Coding-with-Gen-AI/` |

</div>

**Giới thiệu chi tiết:**

- **Sách**: Bản PDF chính thức của giáo trình, cung cấp lý thuyết đầy đủ và giải thích chi tiết về từng chương.
- **Báo cáo chi tiết**: Thư mục `docs` chứa báo cáo tổng hợp và báo cáo từng chương, phục vụ nộp seminar.
- **Mã nguồn gốc**: Toàn bộ code mẫu từ sách, tổ chức theo chương, giúp tham chiếu nhanh.

---

<div align="center">

**Sinh viên thực hiện:** Trương Phú Kiệt - 3122411109   
**Lớp:** DCT122C3 - Ngành Công nghệ Thông tin   
**Cập nhật:** 13/03/2026
