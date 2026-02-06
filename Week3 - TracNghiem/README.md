
# 📋 Tóm Tắt Báo Cáo Tổng Quan Kiến Trúc Phần Mềm

## 📌 1. Giới thiệu chung
Kiến trúc phần mềm đóng vai trò như **nền móng** của hệ thống, quyết định khả năng mở rộng, bảo trì và hiệu suất. Báo cáo này trình bày tổng quan về các kiểu kiến trúc, nguyên tắc thiết kế và giải pháp cho hệ thống hiện đại.

## 🏗️ 2. Các kiểu kiến trúc chính

| Kiến trúc | Đặc điểm | Ưu điểm | Nhược điểm |
|-----------|----------|---------|------------|
| **Monolithic** | Toàn bộ ứng dụng trong một khối | Dễ triển khai, đơn giản | Khó mở rộng, bảo trì |
| **Modular Monolithic** | Phân tách thành mô-đun trong một khối | Dễ bảo trì, có tổ chức | Vẫn còn hạn chế mở rộng |
| **Microservices** | Chia thành dịch vụ nhỏ độc lập | Dễ mở rộng, triển khai linh hoạt | Phức tạp, yêu cầu quản lý nhiều |

## 🧠 3. Nguyên tắc thiết kế cốt lõi
- **KISS** (Keep It Simple, Stupid): Giữ thiết kế đơn giản nhất có thể
- **YAGNI** (You Aren't Gonna Need It): Chỉ thêm tính năng thực sự cần thiết
- **SoC** (Separation of Concerns): Phân tách trách nhiệm rõ ràng
- **SOLID Principles**: Tạo hệ thống linh hoạt, dễ mở rộng

## 🔗 4. Microservices Architecture

### 🎯 Đặc điểm nổi bật
- ✅ **Độc lập**: Mỗi dịch vụ phát triển và triển khai riêng biệt
- ✅ **Mở rộng ngang**: Xử lý tải lớn bằng cách nhân bản dịch vụ
- ✅ **Cách ly lỗi**: Lỗi một dịch vụ không ảnh hưởng toàn hệ thống
- ✅ **Đa công nghệ**: Mỗi dịch vụ có thể dùng công nghệ phù hợp

### 📡 Giao tiếp giữa các dịch vụ
| Phương thức | Ưu điểm | Sử dụng khi |
|-------------|---------|-------------|
| **RESTful API** | Phổ biến, dễ triển khai | Giao tiếp HTTP thông thường |
| **gRPC** | Hiệu suất cao, mã nhị phân | Yêu cầu tốc độ, giao tiếp nội bộ |
| **WebSocket** | Thời gian thực, hai chiều | Ứng dụng chat, thông báo real-time |

### 🗃️ Quản lý dữ liệu
- **Database-per-Service**: Mỗi dịch vụ sở hữu database riêng
- **Data Partitioning**: Phân mảnh ngang/dọc/theo chức năng
- **CQRS**: Tách biệt luồng ghi và đọc để tối ưu hiệu suất
- **Event Sourcing**: Lưu trữ sự kiện thay vì trạng thái cuối
- **Saga Pattern**: Quản lý giao dịch phân tán

## 🛡️ 5. Resilience và Triển khai Hệ thống

### 🔄 Resilience Patterns
| Pattern | Mục đích |
|---------|----------|
| **Retry** | Thử lại khi gặp lỗi tạm thời |
| **Circuit Breaker** | Ngắt kết nối nếu dịch vụ thường xuyên lỗi |
| **Bulkhead** | Phân vùng tài nguyên, tránh lỗi lan rộng |
| **Timeout** | Giới hạn thời gian chờ phản hồi |

### 👁️ Giám sát hệ thống
- **Prometheus**: Thu thập và lưu trữ metrics
- **Grafana**: Trực quan hóa dữ liệu giám sát
- **Elastic Stack**: Phân tích log tập trung

### 🚀 Chiến lược triển khai
| Chiến lược | Mô tả | Ưu điểm |
|------------|-------|---------|
| **Blue-Green** | Hai môi trường song song | Không downtime, dễ rollback |
| **Rolling** | Cập nhật từng phần tuần tự | Giảm rủi ro, resource hiệu quả |
| **Canary** | Triển khai thử nghiệm nhóm nhỏ | Kiểm tra thực tế trước khi mở rộng |

## ⚙️ 6. Bài toán thực tế và Giải pháp

| Bài toán | Giải pháp | Công nghệ/Công cụ |
|----------|-----------|-------------------|
| **Giao tiếp đồng bộ gây độ trễ** | Event-driven Architecture | Kafka, RabbitMQ |
| **Truy vấn database nhiều** | Caching phân tán | Redis, Memcached |
| **Xử lý triệu sự kiện/giây** | Stream processing | Apache Flink, Spark |
| **Giao dịch phân tán** | Saga Pattern + CQRS | - |

## 💡 7. Tư duy Thiết kế Hiệu quả

### 🎯 Nguyên tắc vàng
- **Tránh Over-engineering**: Đừng dùng công nghệ phức tạp nếu không cần
- **Business-driven**: Mọi quyết định phải phục vụ mục tiêu kinh doanh
- **Future-proof**: Thiết kế linh hoạt, dễ thích nghi với thay đổi

### ⚖️ Cân bằng quan trọng
```
Công nghệ phức tạp ↔ Đơn giản hóa
Tính năng đầy đủ ↔ Time-to-market
Tối ưu hóa ↔ Khả năng bảo trì
```

## 📚 8. Phần Đánh giá Kiến thức
Báo cáo bao gồm:
- **15 câu trắc nghiệm** kiểm tra hiểu biết cơ bản
- **17 câu hỏi lý thuyết** phân tích sâu về kiến trúc
- Tập trung vào: Microservices, quản lý dữ liệu, resilience, bài toán thực tế

---

## 🎯 Kết luận
Báo cáo cung cấp **cái nhìn toàn diện** về kiến trúc phần mềm hiện đại, đặc biệt tập trung vào:
- Sự tiến hóa từ Monolithic đến Microservices
- Các nguyên tắc thiết kế quan trọng
- Giải pháp cho thách thức trong hệ thống phân tán
- Tư duy thiết kế hướng đến giá trị kinh doanh

> **"Kiến trúc tốt không chỉ giải quyết vấn đề kỹ thuật, mà còn đóng góp vào thành công kinh doanh."**

---
*Tóm tắt từ báo cáo của Trương Phú Kiệt - 3122411109 - DCT122C3*
