# 🚀 GitHub Copilot Vibe Coding Workshop

> **Chào mừng đến với kỷ nguyên "Vibe Coding"!**
>
> Tại đây, bạn không chỉ viết code. Bạn sẽ đóng vai trò là "Kiến trúc sư phần mềm", chỉ huy AI (GitHub Copilot Agent) để xây dựng, chuyển đổi và vận hành một ứng dụng thực tế.

---

## 📖 1. Bối Cảnh Giả Lập (The Scenario)

**Khách hàng:** Tập đoàn bán lẻ **Contoso**.
**Dự án:** Mạng xã hội thu nhỏ (Micro Social Media App).

🔥 **Thách thức:**
* **Deadline:** Cực gấp! Marketing cần chạy chiến dịch vào tuần tới.
* **Nhân sự:** Hạn chế. Đội ngũ cần sự trợ giúp tối đa từ AI.
* **Yêu cầu kỹ thuật:** Bắt đầu nhanh với MVP (Python/Node.js), sau đó phải **chuyển đổi (Migrate)** sang chuẩn Enterprise (Java/.NET) và đóng gói Container.

---

## 🗺️ 2. Lộ Trình Chinh Phục (The Roadmap)

Hành trình của bạn sẽ trải qua **4 Giai đoạn** với 7 bước thực hành cụ thể:

### 🟢 Giai Đoạn 1: Khởi Động & Chuẩn Bị

#### 1️⃣ Tài liệu Yêu cầu Sản phẩm (PRD)
- **📂 File:** `product-requirements.md`
- **🎯 Nhiệm vụ:** Nạp "ngữ cảnh" cho AI.
- **Chi tiết:** Đây là bản thiết kế của dự án. Chứa các luồng nghiệp vụ: *Đăng ký, Đăng nhập, Feed, Like, Comment*.
- **💡 Mẹo:** Hãy mở file này đầu tiên để Copilot "đọc hiểu" toàn bộ dự án trước khi bắt đầu code.

#### 2️⃣ Thiết lập Môi trường (Setup)
- **📂 File:** [00-setup.md](https://github.com/microsoft/github-copilot-vibe-coding-workshop/blob/main/docs/00-setup.md)
- **🎯 Nhiệm vụ:** Chuẩn bị "Vũ khí".
- **Lựa chọn:**
    - ☁️ **GitHub Codespaces (Khuyên dùng):** Mở trình duyệt là code ngay, không cần cài đặt.
    - 💻 **Local Machine:** Cần cài VS Code, Docker, Git, và các SDK (Python, Node, Java, .NET).
- **🔧 Công cụ AI:** Extension *GitHub Copilot* & *GitHub Copilot Chat*.

---

### 🟡 Giai Đoạn 2: Xây Dựng MVP (Bản chạy thử)

#### 3️⃣ Python Backend
- **📂 File:** [01-python.md](https://github.com/microsoft/github-copilot-vibe-coding-workshop/blob/main/docs/01-python.md)
- **⚙️ Tech Stack:** Python 3.12+, FastAPI.
- **🎯 Hoạt động:**
    - Kích hoạt Agent Mode để dựng cấu trúc dự án.
    - Viết API Endpoints (GET/POST) xử lý dữ liệu User & Post.
    - Chạy thử Swagger UI tại Local.

#### 4️⃣ JavaScript Frontend
- **📂 File:** [02-javascript.md](https://github.com/microsoft/github-copilot-vibe-coding-workshop/blob/main/docs/02-javascript.md)
- **⚙️ Tech Stack:** Node.js, React.
- **🎯 Hoạt động:**
    - Scaffold dự án React hiện đại.
    - Kết nối (Integrate) với Python Backend.
    - Hoàn thiện UI: Danh sách bài viết & Form đăng bài mới.

---

### 🟠 Giai Đoạn 3: Chuyển Đổi & Nâng Cấp (Migration)

#### 5️⃣ Java Backend Migration
- **📂 File:** [03-java.md](https://github.com/microsoft/github-copilot-vibe-coding-workshop/blob/main/docs/03-java.md)
- **⚙️ Tech Stack:** Java 21, Spring Boot.
- **🎯 Thử thách:** "Sếp yêu cầu chuyển sang Java Enterprise".
- **✨ Magic:** Dùng Copilot đọc code Python cũ và **tự động viết lại** logic tương đương bằng Java Spring Boot mà không cần code lại từ đầu.

#### 6️⃣ .NET Frontend Migration
- **📂 File:** [04-dotnet.md](https://github.com/microsoft/github-copilot-vibe-coding-workshop/blob/main/docs/04-dotnet.md)
- **⚙️ Tech Stack:** C#, .NET 9, Blazor.
- **🎯 Thử thách:** "Đồng bộ hóa công nghệ Microsoft".
- **✨ Magic:** Chuyển đổi tư duy từ React Component sang Blazor Component với sự trợ giúp của AI.

---

### 🔵 Giai Đoạn 4: Đóng Gói & Vận Hành

#### 7️⃣ Containerization (Cloud-Native)
- **📂 File:** [05-containerization.md](https://github.com/microsoft/github-copilot-vibe-coding-workshop/blob/main/docs/05-containerization.md)
- **⚙️ Tech Stack:** Docker, Docker Compose.
- **🎯 Nhiệm vụ:** "Code once, Run anywhere".
- **Thực hiện:**
    - Viết `Dockerfile` tối ưu cho từng dịch vụ.
    - Soạn thảo `docker-compose.yml` để khởi chạy toàn bộ hệ thống (Frontend + Backend + DB) chỉ với 1 lệnh duy nhất.

---

## 🏆 3. Bạn Sẽ Nhận Được Gì?

| Kỹ Năng | Mô Tả |
| :--- | :--- |
| 🤖 **Agent Mode Mastery** | Làm chủ khả năng ra lệnh cho AI thực hiện chuỗi tác vụ phức tạp (sửa file, chạy terminal). |
| 🌐 **Polyglot Coding** | Tự tin làm việc trên đa ngôn ngữ (Python, JS, Java, C#) dù bạn không chuyên. |
| 🔄 **App Modernization** | Hiểu quy trình thực tế khi nâng cấp và chuyển đổi công nghệ cho doanh nghiệp. |

---

## 📚 Tài liệu Bổ trợ

Để nắm vững cách sử dụng các lệnh và tính năng nâng cao của Copilot, hãy tham khảo tài liệu chi tiết dưới đây:

👉 **[Xem README GitHub Copilot](README_Github_Copilot.md)**

---

<div align="center">

*GitHub Copilot Vibe Coding Workshop - Let's build together!*

</div>