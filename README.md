
  <div align="center">

  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:667eea,100:764ba2&height=200&section=header&text=SEMINAR%20CHUYÊN%20ĐỀ&fontSize=48&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=SGU26%20-%20Trường%20Đại%20học%20Sài%20Gòn&descAlignY=58&descColor=ddddff"/>

  [![GitHub last commit](https://img.shields.io/github/last-commit/Kietnehi/sgu26_seminar_chuyen_de?style=flat-square&color=blue)](https://github.com/Kietnehi/sgu26_seminar_chuyen_de)
  [![GitHub repo size](https://img.shields.io/github/repo-size/Kietnehi/sgu26_seminar_chuyen_de?style=flat-square&color=green)](https://github.com/Kietnehi/sgu26_seminar_chuyen_de)
  [![GitHub stars](https://img.shields.io/github/stars/Kietnehi/sgu26_seminar_chuyen_de?style=flat-square&color=yellow)](https://github.com/Kietnehi/sgu26_seminar_chuyen_de/stargazers)

  </div>

  ---

  # 📘 SEMINAR CHUYÊN ĐỀ

  ## 📌 Thông tin dự án

  | Thông tin | Chi tiết |
  |-----------|----------|
  | **Tên dự án** | Seminar Chuyên đề |
  | **Học phần** | Seminar Chuyên đề – SGU26 |
  | **Giảng viên hướng dẫn** | TS. Đỗ Như Tài |
  | **Sinh viên thực hiện** | Trương Phú Kiệt |
  | **Mã số sinh viên (MSSV)** | 3122411109 |
  | **Lớp** | DCT122C3 |
  | **Trường** | Trường Đại học Sài Gòn |
  | **Năm học** | 2025 – 2026 |
  | **GitHub Repository** | [sgu26_seminar_chuyen_de](https://github.com/Kietnehi/sgu26_seminar_chuyen_de) |

  ---

  ## 📂 Cấu trúc thư mục

  ```bash
  Seminar chuyên đề/
  ├── 📄 .gitignore
  ├── 📄 DIRECTORY_TREE.md
  ├── 📄 README.md                          ← Tổng quan dự án (file này)
  ├── 📁 image/                             ← Hình ảnh dùng chung
  ├── 📁 Week1 - Vibe Coding/               ← Tuần 1: GitHub Copilot & Vibe Coding
  │   ├── 📄 00_setup.docx                  ← Hướng dẫn thiết lập môi trường
  │   ├── 📄 01_python.docx                 ← Báo cáo thực hành Python Backend
  │   ├── 📄 02_javascript.docx             ← Báo cáo thực hành JavaScript Frontend
  │   ├── 📄 03_java.docx                   ← Báo cáo migrate sang Java Spring Boot
  │   ├── 📄 04-dotnet_report.docx          ← Báo cáo migrate sang .NET Blazor
  │   ├── 📄 05-containerization_report.docx← Báo cáo Docker Containerization
  │   ├── 📄 Báo cáo tổng.docx              ← Báo cáo tổng kết tuần 1
  │   ├── 📄 README.md                      ← Mô tả chi tiết tuần 1
  │   └── 📄 README_Github_Copilot.md       ← Hướng dẫn sử dụng GitHub Copilot
  ├── 📁 Week2 - N8N/                       ← Tuần 2: N8N Workflow Automation
  │   ├── 📄 Bai02_AiAgent_TruongPhuKiet_3122411109.docx ← Báo cáo AI Agent
  │   ├── 📄 README.md                      ← Mô tả chi tiết tuần 2
  │   ├── 📄 clean_msg.js                   ← Script xử lý/làm sạch tin nhắn
  │   ├── 📄 docker-compose.yml             ← Cấu hình Docker Compose cho N8N
  │   ├── 📄 n8n_account.txt               ← Ghi chú tài khoản N8N
  │   ├── 📄 n8n_slide.pdf                  ← Slide thuyết trình N8N
  │   ├── 📄 promt.txt                      ← Các mẫu prompt AI dùng trong workflow
  │   ├── 📁 image/                         ← Hình ảnh minh họa workflow
  │   └── 📁 n8n_data/                      ← Dữ liệu persist của n8n
  │       ├── 📄 config                     ← File cấu hình N8N
  │       ├── 📄 database.sqlite            ← CSDL SQLite lưu workflow & dữ liệu
  │       ├── 📄 database.sqlite-shm        ← Shared memory file của SQLite
  │       ├── 📄 database.sqlite-wal        ← Write-ahead log của SQLite
  │       ├── 📄 crash.journal              ← Nhật ký crash (nếu có)
  │       ├── 📄 n8nEventLog.log            ← Log sự kiện N8N
  │       └── 📁 nodes/                     ← Custom nodes
  │           └── 📄 package.json           ← Khai báo dependency custom nodes
  ├── 📁 Week3 - TracNghiem/                ← Tuần 3: Trắc nghiệm & Kiến trúc PM
  │   ├── 📄 BT03_TRUONGPHUKIET-3122411109.docx ← Bài tập trắc nghiệm nộp bài
  │   └── 📄 README.md                      ← Tóm tắt kiến trúc phần mềm
  ├── 📁 Week4-CSLT-GENAI/                  ← Tuần 4: Cơ sở lý thuyết & Lab GenAI
  │   ├── 📄 2025 - Supercharged Coding with GenAI - Packt.pdf ← Tài liệu chính
  │   ├── 📁 Lab_3122411109_TruongPhuKiet/  ← Bài lab cá nhân theo chương
  │   │   ├── 📁 lab2/                      ← Lab OpenAI API cơ bản
  │   │   ├── 📁 lab3/                      ← Lab GitHub Copilot thực hành
  │   │   ├── 📁 lab4/                      ← Lab Prompt Engineering
  │   │   └── 📁 lab5/                      ← Lab Prompting với API/Copilot
  │   └── 📁 Supercharged-Coding-with-Gen-AI/ ← Source code tham chiếu theo chương
  ├── 📁 Week5-AdvCodingGenAI/              ← Tuần 5: Advanced Coding with GenAI
  │   ├── 📄 README.md                      ← Báo cáo chi tiết tuần 5 (Chapter 6-11, Lab 6-11)
  │   ├── 📄 2025 - Supercharged Coding with GenAI - Packt.pdf ← Giáo trình chính tuần 5
  │   ├── 📁 docs/                          ← Báo cáo tổng hợp Chapter 6-11 và tài liệu chi tiết từng chương
  │   │   ├── 📄 Báo-cáo-tổng-Chapter-6-11.docx ← Báo cáo tổng hợp toàn bộ nội dung tuần 5
  │   │   ├── 📄 Chapter 6 + 7.docx         ← Ghi chú lý thuyết về explain/debug/refactor code với GenAI
  │   │   ├── 📄 Chapter-8.docx             ← Ghi chú về code generation strategies
  │   │   ├── 📄 Chapter-9.docx             ← Ghi chú về prompting strategies
  │   │   ├── 📄 Chapter 10.docx            ← Ghi chú về refactoring workflows với GenAI
  │   │   └── 📄 Chapter 11.docx            ← Ghi chú về fine-tuning và đánh giá mô hình
  │   ├── 📁 Lab_3122411109_TruongPhuKiet/  ← Các bài Lab thực hành nâng cao
  │   │   ├── 📁 lab6/                      ← Lab sinh statistical text bằng notebook
  │   │   ├── 📁 lab7/                      ← Lab explain/debug mã Python và Docker với OpenAI API
  │   │   ├── 📁 lab8/                      ← Lab code generation strategies (few-shot, CoT, template)
  │   │   ├── 📁 lab9/                      ← Lab prompting strategies (Baseline, CoT, Chaining)
  │   │   ├── 📁 lab10/                     ← Lab refactor Flask Distance API (NumPy vectorization)
  │   │   └── 📁 lab11/                     ← Lab fine-tuning, dataset conversion và so sánh mô hình
  │   └── 📁 Supercharged-Coding-with-Gen-AI/ ← Source code tham khảo từ giáo trình (ch2-ch15)
  ```

  > 📌 *Lưu ý: Một số file có đuôi `.docx`, `.pdf` có thể thay đổi tùy theo phiên bản nộp bài.*

  ---

  ## 📝 Giới thiệu tổng quan

  Repository **Seminar Chuyên đề** được sử dụng để lưu trữ **toàn bộ bài tập, tài liệu và nội dung thực hành theo từng tuần** của học phần *Seminar Chuyên đề* – SGU26.

  Mục tiêu của học phần là giúp sinh viên tiếp cận và thực hành các **công nghệ hiện đại** trong phát triển phần mềm, bao gồm:
  - Lập trình có sự hỗ trợ của AI (AI-assisted coding)
  - Tự động hóa quy trình bằng no-code / low-code (N8N)
  - Kiến trúc phần mềm doanh nghiệp hiện đại

  ---

  ## 📅 Tổng quan các tuần học

  | Tuần | Chủ đề | Công nghệ | Trạng thái |
  |------|--------|-----------|------------|
  | Week 1 | Vibe Coding với GitHub Copilot | Python, FastAPI, React, Java, .NET, Docker | ✅ Hoàn thành |
  | Week 2 | N8N Workflow Automation & AI Agent | N8N, Docker, JavaScript, AI Prompt | ✅ Hoàn thành |
  | Week 3 | Trắc nghiệm & Kiến trúc phần mềm | Microservices, SOLID, CQRS, Kafka | ✅ Hoàn thành |
  | Week 4 | CSLT GenAI & Lab thực hành | OpenAI API, GitHub Copilot, Prompt Engineering, Python | ✅ Hoàn thành |
  | Week 5 | Advanced Coding with GenAI | Flask, NumPy, OpenAI API, GitHub Copilot, Prompt Engineering | ✅ Hoàn thành |

  ---

  ## 🗂️ Chi tiết từng tuần

  ### 📗 [Week 1 – Vibe Coding với GitHub Copilot](Week1%20-%20Vibe%20Coding/README.md)

  > **Mục tiêu**: Trải nghiệm quy trình "Vibe Coding" – lập trình với AI như một kiến trúc sư chỉ huy GitHub Copilot Agent để xây dựng và migrate toàn bộ ứng dụng.

  #### 🎯 Kịch bản thực hành
  Xây dựng một **Micro Social Media App** cho tập đoàn bán lẻ **Contoso** với deadline cực gấp, trải qua 4 giai đoạn:

  | Giai đoạn | Nội dung | Tech Stack |
  |-----------|----------|------------|
  | 🟢 Giai đoạn 1 | Thiết lập môi trường & đọc PRD | GitHub Copilot, VS Code / Codespaces |
  | 🟡 Giai đoạn 2 | Xây dựng MVP | Python 3.12+, FastAPI, Node.js, React |
  | 🟠 Giai đoạn 3 | Migration sang Enterprise | Java 21, Spring Boot, C#, .NET 9, Blazor |
  | 🔵 Giai đoạn 4 | Containerization & Production | Docker, Docker Compose |

  #### 📦 Kết quả đạt được
  - ✅ Xây dựng REST API với **Python FastAPI** (CRUD Users & Posts)
  - ✅ Tích hợp **React Frontend** với Python Backend
  - ✅ **Migrate** toàn bộ Python → **Java Spring Boot** bằng AI
  - ✅ **Migrate** React → **Blazor (.NET 9)** bằng AI
  - ✅ **Dockerize** toàn bộ stack thành `docker-compose.yml`

  #### 🛠️ Công cụ & Công nghệ
  `GitHub Copilot` `Python` `FastAPI` `Node.js` `React` `Java` `Spring Boot` `C#` `.NET 9` `Blazor` `Docker`

  ---
  ## 📘 [Week 2 – N8N Workflow Automation & AI Agent](Week2%20-%20N8N/README.md)

  > **Mục tiêu**: Xây dựng và vận hành các workflow tự động hóa thực tế bằng N8N, tích hợp AI Agent để xử lý thông minh.

  ---

  ## 🎯 Nội dung thực hành

  ### 1. Cài đặt và cấu hình N8N
  - Chạy N8N bằng Docker Compose
  - Cấu hình biến môi trường, authentication, webhook URL
  - Quản lý dữ liệu persist với SQLite

  ### 2. Xây dựng Workflow
  - Thiết kế các workflow tự động xử lý dữ liệu
  - Tích hợp HTTP Request, Webhook Trigger
  - Xử lý và làm sạch tin nhắn với `clean_msg.js`

  ### 3. Tích hợp AI Agent
  - Kết nối N8N với các mô hình AI (LLM)
  - Thiết kế prompt templates trong `prompt.txt`
  - Xây dựng luồng chat thông minh tự động

  ### 4. Custom Nodes
  - Phát triển custom node bằng Node.js
  - Tích hợp vào N8N runtime

  ### 5. N8N Quick Tunnels (Personal Repository)

  Repo cá nhân:  
  👉 https://github.com/Kietnehi/n8n_quick_tunnels

  Cho phép tạo **public tunnel cho N8N khi chạy local**

  Hỗ trợ:
  - Cloudflared Tunnel
  - Ngrok Tunnel

  Hướng dẫn:
  - Chạy N8N ở môi trường local
  - Tạo public tunnel để expose N8N ra internet
  - Cấu hình webhook URL tương ứng cho Telegram / Webhook / AI Agent

  Phục vụ mục đích:
  - Test webhook nhanh
  - Demo workflow
  - Tích hợp hệ thống bên ngoài khi đang phát triển local

  ---

  ## ⚙️ Cách chạy nhanh

  ```bash
  # Di chuyển vào thư mục Week2
  cd "Week2 - N8N"

  # Khởi động N8N bằng Docker
  docker-compose up -d

  # Truy cập giao diện tại
  # http://localhost:5678
  ```

  ## 🛠️ Công cụ & Công nghệ

  `N8N` `Docker` `Docker Compose` `JavaScript` `SQLite`  `Webhook` `AI Agent` `LLM`  
  `Cloudflared` `Ngrok` `Tunneling` `Reverse Proxy`

  ---

  ### 📙 [Week 3 – Trắc nghiệm & Kiến trúc Phần mềm](Week3%20-%20TracNghiem/README.md)

  > **Mục tiêu**: Ôn tập và kiểm tra kiến thức về kiến trúc phần mềm hiện đại, từ Monolithic đến Microservices.

  #### 📚 Nội dung kiến thức

  **Các kiểu kiến trúc phần mềm**

  | Kiến trúc | Đặc điểm | Phù hợp khi |
  |-----------|----------|-------------|
  | **Monolithic** | Toàn bộ trong một khối | Ứng dụng nhỏ, đơn giản |
  | **Modular Monolithic** | Phân module trong một khối | Team nhỏ, cần tổ chức tốt |
  | **Microservices** | Dịch vụ nhỏ độc lập | Hệ thống lớn, scale cao |

  **Nguyên tắc thiết kế cốt lõi**
  - **SOLID** – Nguyên lý thiết kế hướng đối tượng
  - **KISS** – Giữ đơn giản tối đa
  - **YAGNI** – Chỉ làm những gì thực sự cần
  - **SoC** – Phân tách trách nhiệm rõ ràng

  **Patterns & Công nghệ nâng cao**
  - **CQRS** – Tách biệt luồng đọc/ghi
  - **Event Sourcing** – Lưu trạng thái bằng sự kiện
  - **Saga Pattern** – Giao dịch phân tán
  - **Circuit Breaker** – Chống lỗi lan rộng
  - **Kafka / RabbitMQ** – Message broker
  - **Redis** – Caching phân tán
  - **Prometheus + Grafana** – Monitoring & Observability

  #### 🛠️ Công cụ & Công nghệ
  `Microservices` `Docker` `Kafka` `Redis` `gRPC` `REST` `CQRS` `Saga` `Prometheus` `Grafana`

  ---


  ### 📕 [Week 4 – CSLT GenAI & Lab thực hành](Week4-CSLT-GENAI/README.md)

  > **Mục tiêu**: Hệ thống hóa cơ sở lý thuyết về GenAI trong lập trình và thực hành trực tiếp với OpenAI API, GitHub Copilot và Prompt Engineering.

  #### 📚 Nội dung chính
  - Tóm tắt kiến thức và thực hành theo từng chương trong giáo trình **Supercharged Coding with GenAI**
  - Thực hành OpenAI API từ gọi chat cơ bản đến tinh chỉnh tham số
  - Thực hành GitHub Copilot trên IDE (completion, chat, fix, explain)
  - Áp dụng phương pháp viết prompt theo chuẩn 5S để tăng chất lượng đầu ra mã nguồn

  #### 🧪 Cấu trúc lab
  - `lab2`: Khởi đầu với OpenAI API
  - `lab3`: GitHub Copilot với PyCharm, VS Code và Notebook
  - `lab4`: Prompt Engineering với ChatGPT
  - `lab5`: Prompt Engineering với OpenAI API và Copilot

  #### 🛠️ Công cụ & Công nghệ
  `OpenAI API` `GitHub Copilot` `Python` `Prompt Engineering` `Jupyter Notebook` `VS Code` `PyCharm`

  ---

  ### 📒 [Week 5 – Advanced Coding with GenAI](Week5-AdvCodingGenAI/README.md)

  > **Mục tiêu**: Làm chủ các kỹ thuật GenAI nâng cao thông qua chuỗi thực nghiệm từ Chapter 6 đến 11, tập trung vào tối ưu hóa hiệu suất, chiến lược nhắc (prompting) chuyên sâu và tinh chỉnh mô hình (fine-tuning).

  #### 📚 Nội dung chính
  - **Hệ thống hóa kiến thức**: Tóm tắt chi tiết Chapter 6-11 trong thư mục `docs/`, bao gồm giải thích mã, gỡ lỗi, sinh mã và các chiến lược refactoring.
  - **Chiến lược Prompting**: Thực nghiệm so sánh hiệu quả giữa các phương pháp tiếp cận từ cơ bản đến phức tạp.
  - **Tối ưu hóa mã nguồn**: Áp dụng NumPy vectorization để thay thế các vòng lặp lồng nhau (nested loops) truyền thống.
  - **Fine-tuning & Dataset**: Quy trình chuẩn bị dữ liệu, huấn luyện và chuyển đổi định dạng dataset để tương thích với nhiều mô hình khác nhau (OpenAI, Gemini).

  #### 🧪 Hệ thống Lab thực hành chi tiết

  | Lab | Trọng tâm thực hành | Công nghệ & Kỹ thuật | Kết quả đạt được |
  |-----|--------------------|---------------------|-----------------|
  | `lab6` | Statistical Text Generation | `Jupyter Notebook`, `Python` | Sinh chuỗi ký tự dựa trên xác suất n-gram từ tập dữ liệu Reuters. |
  | `lab7` | Explain & Debug API | `OpenAI API`, `Docker`, `Flask` | Phân tích luồng dữ liệu, giải thích mã nguồn Dockerfile và sửa lỗi logic API Manhattan. |
  | `lab8` | Code Gen Strategies | `Few-shot`, `CoT`, `Iterative` | Áp dụng template-based và iterative prompting để tự động sửa lỗi cú pháp và logic. |
  | `lab9` | Prompting Strategies | `Baseline`, `CoT`, `Chaining` | So sánh 5 chiến lược: Baseline, Copilot, Chain of Thought, Naive Chaining và Selective Chaining về chi phí (tokens) và thời gian. |
  | `lab10` | High-Perf Refactoring | `NumPy`, `Vectorization`, `Flask` | Tối ưu hóa thuật toán tính khoảng cách L2, loại bỏ vòng lặp để tăng tốc độ xử lý API. |
  | `lab11` | Fine-tuning Workflow | `JSONL`, `Fine-tuning`, `convert.py` | Huấn luyện mô hình chuyên biệt sinh code Python; phát triển script chuyển đổi dataset OpenAI → Gemini (.json). |

  #### 📂 Thành phần nổi bật
  - **`Week5-AdvCodingGenAI/docs/`**: Bộ sưu tập báo cáo chi tiết từng chương (Chapter 6-11) và báo cáo tổng hợp.
  - **`Lab_3122411109_TruongPhuKiet/`**: Không gian thực nghiệm với mã nguồn Python, kịch bản prompt và các script so sánh tự động.
  - **`Supercharged-Coding-with-Gen-AI/`**: Toàn bộ mã nguồn tham khảo đi kèm giáo trình (Ch2 - Ch15).

  #### 🛠️ Công cụ & Công nghệ
  `OpenAI API (gpt-4o-mini, o3-mini)` `GitHub Copilot` `Python` `Flask` `NumPy` `Pandas` `Docker` `Fine-tuning` `Prompt Engineering`

  ---
  

  ## 🔗 Author's Github

  <div align="center">

  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&height=120&section=header"/>

  <p align="center">
    <a href="https://github.com/Kietnehi">
      <img src="https://github.com/Kietnehi.png" width="140" height="140" style="border-radius: 50%; border: 4px solid #A371F7;" alt="Avatar Trương Phú Kiệt"/>
    </a>
  </p>

  <h3>🚀 Trương Phú Kiệt</h3>

  <a href="https://github.com/Kietnehi">
    <img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&pause=1000&color=236AD3&background=00000000&center=true&vCenter=true&width=435&lines=Student+@+Sai+Gon+University;Fullstack+Dev+%26+AI+Researcher;SGU26+Seminar+Chuyen+De" alt="Typing SVG" />
  </a>

  <br/><br/>

  <p align="center">
    <img src="https://img.shields.io/badge/SGU-Sai_Gon_University-0056D2?style=flat-square&logo=google-scholar&logoColor=white" alt="SGU"/>
    <img src="https://img.shields.io/badge/Base-Ho_Chi_Minh_City-FF4B4B?style=flat-square&logo=google-maps&logoColor=white" alt="HCMC"/>
  </p>

  <p align="center">
    <a href="https://github.com/Kietnehi?tab=followers">
      <img src="https://img.shields.io/github/followers/Kietnehi?label=Followers&style=flat-square&logo=github"/>
    </a>
    <a href="https://github.com/Kietnehi">
      <img src="https://img.shields.io/github/stars/Kietnehi?label=Stars&style=flat-square&logo=github"/>
    </a>
  </p>

  <h3>🛠 Tech Stack</h3>
  <p align="center">
    <a href="https://skillicons.dev">
      <img src="https://skillicons.dev/icons?i=docker,python,react,nodejs,mongodb,git,fastapi,pytorch&theme=light" alt="My Skills"/>
    </a>
  </p>

  <br/>

  <h3>📘 SGU26 – Seminar Course</h3>
  <p align="center">
    <a href="https://github.com/Kietnehi/sgu26_seminar_chuyen_de">
      <img src="https://img.shields.io/github/stars/Kietnehi/sgu26_seminar_chuyen_de?style=for-the-badge&color=yellow" alt="Stars"/>
      <img src="https://img.shields.io/github/forks/Kietnehi/sgu26_seminar_chuyen_de?style=for-the-badge&color=orange" alt="Forks"/>
      <img src="https://img.shields.io/github/issues/Kietnehi/sgu26_seminar_chuyen_de?style=for-the-badge&color=red" alt="Issues"/>
    </a>
  </p>

  <!-- Quote động -->
  <p align="center">
    <img src="https://quotes-github-readme.vercel.app/api?type=horizontal&theme=dark" alt="Daily Quote"/>
  </p>

  <p align="center">
  <i>Thank you for stopping by! Don’t forget to give this repo a <b>⭐️ Star</b> if you find it useful.</i>
  </p>

  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&height=80&section=footer"/>

  </div>

