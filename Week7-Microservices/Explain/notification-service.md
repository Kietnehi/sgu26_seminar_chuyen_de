# Notification Service - Giải thích chi tiết

## 1. Tổng quan

**Notification Service** là một microservice trong hệ thống Event-Driven Architecture, chịu trách nhiệm nhận và xử lý các thông báo từ các service khác thông qua Apache Kafka, sau đó gửi email xác nhận đến khách hàng.

### Vai trò trong hệ thống
- **Event Consumer**: Subscribe Kafka topic `notificationTopic` để nhận thông báo từ order-service
- **Email Notification**: Gửi email xác nhận đơn hàng thông qua Mailtrap
- **Monitoring**: Tích hợp Actuator, Prometheus và Zipkin để giám sát và tracing

---

## 2. Kiến trúc & Công nghệ

### 2.1. Dependencies chính

| Dependency | Mục đích |
|------------|----------|
| **Spring Web** | REST API foundation (inherited từ parent POM) |
| **Spring Kafka** | Kết nối và xử lý Kafka messages |
| **Eureka Client** | Đăng ký với Discovery Server để các service khác có thể tìm thấy |
| **Spring Boot Actuator** | Health checks và metrics exposure |
| **Micrometer Registry Prometheus** | Export metrics cho Prometheus monitoring |
| **Micrometer Tracing (Zipkin)** | Distributed tracing để debug và theo dõi requests |
| **Spring Mail** | Gửi email thông qua Mailtrap SMTP |
| **Lombok** | Giảm boilerplate code (@Data, @Builder, @AllArgsConstructor, ...) |

### 2.2. Cấu trúc thư mục

```
notification-service/
├── src/main/java/vn/hdbank/intern/
│   ├── NotificationServiceApplication.java      # Entry point
│   ├── config/
│   │   ├── KafkaConsumerConfig.java             # Kafka consumer configuration
│   │   └── AppConfig.java                       # ObjectMapper bean configuration
│   ├── dto/
│   │   └── OrderNotificationMessage.java        # DTO cho Kafka message
│   └── event/
│       ├── OrderEventConsumer.java              # Kafka listener
│       └── ProcessConsumer.java                 # Email sending service
├── src/main/resources/
│   └── application.properties                   # Configuration
├── src/test/java/intern/
│   └── NotificationServiceTest.java             # Unit tests với Testcontainers
├── Dockerfile                                   # Docker image definition
└── pom.xml                                      # Maven dependencies
```

---

## 3. Chi tiết các thành phần

### 3.1. NotificationServiceApplication.java

```java
@EnableDiscoveryClient
@SpringBootApplication
public class NotificationServiceApplication {
    public static void main(String[] args) {
        SpringApplication.run(NotificationServiceApplication.class, args);
    }
}
```

**Giải thích:**
- `@EnableDiscoveryClient`: Đăng ký service với Eureka Discovery Server, cho phép service discovery
- `@SpringBootApplication`: Auto-configuration, component scanning, và Spring Boot features
- Chạy trên **port 8084**

---

### 3.2. KafkaConsumerConfig.java

```java
@Configuration
public class KafkaConsumerConfig {
    @Bean
    public ConsumerFactory<String, String> consumerFactory() {
        Map<String, Object> config = new HashMap<>();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "localhost:9092, localhost:9094, localhost:9096");
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "notification-group");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);
        return new DefaultKafkaConsumerFactory<>(config);
    }

    @Bean
    public ConcurrentKafkaListenerContainerFactory<String, String> kafkaListenerContainerFactory() {
        ConcurrentKafkaListenerContainerFactory<String, String> factory = 
            new ConcurrentKafkaListenerContainerFactory<>();
        factory.setConsumerFactory(consumerFactory());
        return factory;
    }
}
```

**Giải thích:**
- **Bootstrap Servers**: Kết nối đến Kafka cluster (3 brokers cho high availability)
  - Local: `localhost:9092, localhost:9094, localhost:9096`
  - Docker (commented): `kafka-1:9092, kafka-2:9094, kafka-3:9096`
- **Group ID**: `notification-group` - xác định consumer group, Kafka dùng để theo dõi offset
- **Deserializer**: Chuyển đổi message từ binary sang String
- **ConcurrentKafkaListenerContainerFactory**: Cho phép chạy multiple Kafka listeners concurrently

---

### 3.3. OrderNotificationMessage.java (DTO)

```java
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class OrderNotificationMessage {
    private String orderNumber;
    private String message;
}
```

**Giải thích:**
- DTO để parse JSON message từ Kafka topic
- Format: `{"orderNumber": "ORD123", "message": "Order Placed Successfully"}`
- Sử dụng Lombok để tự động generate getters, setters, builders, constructors

---

### 3.4. OrderEventConsumer.java (Kafka Listener)

```java
@Service
@Slf4j
public class OrderEventConsumer {
    private final ProcessConsumer processConsumer;
    private final ObjectMapper objectMapper;

    @KafkaListener(topics = "notificationTopic", groupId = "notification-group")
    public void listen(String message) {
        log.info("Received notification message: {}", message);
        
        if (message == null || message.isEmpty()) {
            log.warn("Received empty message, skipping processing ........ ");
            return;
        }

        try {
            // Parse JSON message
            OrderNotificationMessage notificationMessage = objectMapper.readValue(message, OrderNotificationMessage.class);
            
            log.info("Processing order notification - Order Number: {}, Message: {}", 
                    notificationMessage.getOrderNumber(), notificationMessage.getMessage());
            
            // Send email
            String to = "yentuan130803@gmail.com";
            String subject = "ORDER CONFIRMATION - " + notificationMessage.getOrderNumber();
            String text = "Dear Customer,\n\nYour order " + notificationMessage.getOrderNumber() + 
                         " has been placed successfully.\n\nMessage: " + notificationMessage.getMessage() + 
                         "\n\nThank you for your order!";
            
            processConsumer.sendEmail(to, subject, text);
            
        } catch (JsonProcessingException e) {
            log.error("Failed to parse notification message: {}. Error: {}", message, e.getMessage());
            // Fallback: treat raw message as plain text
            processConsumer.sendEmail("yentuan130803@gmail.com", "ORDER", message);
        }
    }
}
```

**Giải thích:**
- **@KafkaListener**: Automatically listens to `notificationTopic` với consumer group `notification-group`
- **JSON Parsing**: Sử dụng ObjectMapper để parse JSON message thành DTO
- **Error Handling**: 
  - Nếu message là JSON hợp lệ → extract orderNumber và message → gửi email với subject chi tiết
  - Nếu message không phải JSON → fallback coi message là plain text
  - Nếu message null/empty → log warning và bỏ qua
- **Logging**: Ghi log toàn bộ quá trình nhận và xử lý message

---

### 3.5. ProcessConsumer.java (Email Service)

```java
@Service
@Slf4j
public class ProcessConsumer {
    private final JavaMailSender mailSender;

    public void sendEmail(String to, String subject, String text) {
        SimpleMailMessage message = new SimpleMailMessage();
        message.setFrom("smtp@mailtrap.io");
        message.setTo(to);
        message.setSubject(subject);
        message.setText(text);

        mailSender.send(message);
        System.out.println("Email sent successfully!");
    }
}
```

**Giải thích:**
- Sử dụng **JavaMailSender** của Spring để gửi email
- Cấu hình SMTP qua **Mailtrap** (dịch vụ test email)
- Tạo `SimpleMailMessage` với from, to, subject, text
- **Mailtrap** không gửi email thật mà chỉ để test và xem log email

---

## 4. Configuration (application.properties)

### 4.1. Application Info
```properties
spring.application.name=notification-service
server.port=8084
```
- Tên service dùng để đăng ký với Eureka
- Chạy trên port 8084

### 4.2. Eureka Discovery
```properties
eureka.client.serviceUrl.defaultZone=http://localhost:8761/eureka/
eureka.client.register-with-eureka=true
eureka.client.fetch-registry=true
spring.security.user.name=eureka
spring.security.user.password=password
```
- Đăng ký với Eureka Server tại `localhost:8761`
- Credentials để authenticate với Eureka (bảo mật)

### 4.3. Kafka Consumer
```properties
spring.kafka.consumer.auto-offset-reset=earliest
spring.kafka.consumer.enable-auto-commit=true
spring.kafka.consumer.key-deserializer=org.apache.kafka.common.serialization.StringDeserializer
spring.kafka.consumer.value-deserializer=org.apache.kafka.common.serialization.StringDeserializer
```
- **auto-offset-reset=earliest**: Nếu chưa có offset, đọc từ đầu topic
- **enable-auto-commit=true**: Tự động commit offset sau khi xử lý message
- **Deserializers**: Chuyển đổi Kafka message binary data sang String

### 4.4. Mail Configuration (Mailtrap)
```properties
spring.mail.host=sandbox.smtp.mailtrap.io
spring.mail.port=587
spring.mail.username=9ac3d8b712f719
spring.mail.password=fdce9359988185
spring.mail.properties.mail.smtp.auth=true
spring.mail.properties.mail.smtp.starttls.enable=true
```
- SMTP server của Mailtrap để test email
- Port 587 với STARTTLS để bảo mật
- Credentials được cung cấp bởi Mailtrap

### 4.5. Database (Disabled)
```properties
spring.autoconfigure.exclude=org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration
spring.jpa.hibernate.ddl-auto=none
```
- Service này **không dùng database** vì chỉ nhận message và gửi email
- Exclude DataSource auto-configuration để giảm resource usage

### 4.6. Actuator & Prometheus
```properties
management.endpoints.web.exposure.include=health,info,prometheus,metrics
management.endpoint.health.show-details=always
management.metrics.export.prometheus.enabled=true
```
- **Exposes endpoints**:
  - `/actuator/health` - Health check chi tiết
  - `/actuator/info` - Application info
  - `/actuator/prometheus` - Metrics cho Prometheus scraping
  - `/actuator/metrics` - Application metrics
- **show-details=always**: Luôn hiển thị chi tiết health (DB, disk, etc.)

### 4.7. Zipkin Tracing
```properties
management.zipkin.tracing.endpoint=http://localhost:9411/api/v2/spans
management.tracing.sampling.probability=1.0
spring.zipkin.base-url=http://localhost:9411
```
- **Zipkin server** tại `localhost:9411` để collect traces
- **sampling.probability=1.0**: Sample 100% requests (cho debugging)
- Distributed tracing giúp theo dõi request flow qua các services

---

## 5. Testing

### NotificationServiceTest.java

```java
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@Testcontainers
public class NotificationServiceTest {

    @Container
    static KafkaContainer kafka = new KafkaContainer(DockerImageName.parse("bitnami/kafka:latest"));

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final OrderEventConsumer orderEventConsumer;

    @DynamicPropertySource
    static void configureProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.kafka.bootstrap-servers", kafka::getBootstrapServers);
    }

    @Test
    void testReceiveValidKafkaMessage() { ... }

    @Test
    void testHandleInvalidKafkaMessage() { ... }

    @Test
    void testHandleEmptyMessage() { ... }

    @Test
    void testHandleNullMessage() { ... }
}
```

**Giải thích:**
- **@Testcontainers**: Tự động start/stop Kafka container khi test
- **KafkaContainer**: Chạy Kafka trong Docker để test integration
- **@DynamicPropertySource**: Override Kafka bootstrap servers để trỏ đến container
- **4 Test cases**:
  1. **Valid JSON message**: Kiểm tra xử lý message đúng format
  2. **Invalid message**: Kiểm tra fallback khi message không phải JSON
  3. **Empty message**: Kiểm tra xử lý message rỗng
  4. **Null message**: Kiểm tra xử lý message null

---

## 6. Docker Deployment

### Dockerfile

```dockerfile
FROM openjdk:21
WORKDIR /app
ADD target/notification-service-0.0.1-SNAPSHOT.jar app.jar
EXPOSE 8084
ENTRYPOINT ["java", "-jar", "app.jar"]
```

**Giải thích:**
- **Base image**: OpenJDK 21 (matching project Java version)
- **WORKDIR**: Set working directory trong container
- **ADD**: Copy JAR file từ host vào container
- **EXPOSE**: Document rằng service chạy trên port 8084
- **ENTRYPOINT**: Chạy application khi container start

**Build & Run:**
```bash
# Build JAR
mvn clean package -DskipTests

# Build Docker image
docker build -t notification-service .

# Run container
docker run -p 8084:8084 notification-service
```

---

## 7. Luồng xử lý (Message Flow)

```
Order Service                    Kafka Topic                  Notification Service
     │                               │                                │
     │  1. Create Order              │                                │
     ├──────────────────────────────>│                                │
     │                               │                                │
     │  2. Publish message           │                                │
     │     {"orderNumber":"ORD123",  │                                │
     │      "message":"Order Placed  │                                │
     │      Successfully"}           │                                │
     ├──────────────────────────────>│                                │
     │                               │                                │
     │                               │  3. @KafkaListener receives   │
     │                               │     message                    │
     │                               ├───────────────────────────────>│
     │                               │                                │
     │                               │  4. Parse JSON → DTO          │
     │                               │                                │
     │                               │  5. ProcessConsumer.sendEmail()│
     │                               │                                │
     │                               ├───────────────────────────────>│ Mailtrap SMTP
     │                               │                                │
     │                               │  6. Email sent ✓              │
     │                               │  7. Log success ✓             │
```

**Các bước:**
1. **Order Service** tạo đơn hàng thành công
2. **Order Service** publish message đến Kafka topic `notificationTopic`
3. **Notification Service** (với `@KafkaListener`) nhận message
4. Parse JSON message thành `OrderNotificationMessage` DTO
5. Gọi `ProcessConsumer.sendEmail()` để gửi email
6. Email được gửi đến Mailtrap SMTP server
7. Log kết quả xử lý

---

## 8. Endpoints

### Health Check
```
GET http://localhost:8084/actuator/health
```
**Response:**
```json
{
  "status": "UP",
  "components": {
    "diskSpace": { "status": "UP" },
    "ping": { "status": "UP" }
  }
}
```

### Prometheus Metrics
```
GET http://localhost:8084/actuator/prometheus
```
**Response:** Prometheus-format metrics (CPU, memory, Kafka consumer lag, etc.)

### Application Metrics
```
GET http://localhost:8084/actuator/metrics
```
**Response:** JSON danh sách các metrics có sẵn

---

## 9. Các cải tiến đã thực hiện so với requirements

| Requirement | Implementation |
|-------------|----------------|
| ✅ Nhận sự kiện từ Kafka | Subscribe `notificationTopic` |
| ✅ JSON message format | Parse `{"orderNumber": "...", "message": "..."}` |
| ✅ Ghi log thông báo | Slf4j logging |
| ⚠️ Lưu vào database (tùy chọn) | Không dùng DB (chỉ gửi email) |
| ✅ Giả lập gửi email | Mailtrap integration |
| ✅ Eureka Discovery | Đăng ký với Eureka Server |
| ✅ Actuator + Prometheus | Expose health, prometheus endpoints |
| ✅ Zipkin Tracing | Distributed tracing configured |
| ✅ Tests | 4 test cases với Testcontainers |
| ✅ Docker | Dockerfile optimized |

---

## 10. Phần mở rộng (có thể phát triển thêm)

### 10.1. Retry Mechanism
Thêm retry khi gửi email thất bại:
```java
@Retryable(value = {MailSendException.class}, maxAttempts = 3, backoff = @Backoff(delay = 2000))
public void sendEmail(String to, String subject, String text) { ... }
```

### 10.2. Dead Letter Topic (DLT)
Chuyển messages lỗi sang DLT để xử lý sau:
```java
@Bean
public ConcurrentKafkaListenerContainerFactory<String, String> kafkaListenerContainerFactory() {
    factory.getContainerProperties().setAckMode(ContainerProperties.AckMode.RECORD);
    factory.setCommonErrorHandler(new DefaultErrorHandler(new DeadLetterPublishingRecoverer(kafkaTemplate)));
    return factory;
}
```

### 10.3. Real Email Service
Thay Mailtrap bằng dịch vụ email thật (SendGrid, AWS SES, ...)

### 10.4. Database Integration
Lưu notification history vào database để tracking và auditing

### 10.5. Kubernetes Deployment
Deploy lên Kubernetes với:
- Deployment cho notification-service
- ConfigMap cho application.properties
- Service để expose port 8084
- Horizontal Pod Autoscaler cho scaling

---

## 11. Troubleshooting

### Vấn đề thường gặp

**1. Cannot connect to Kafka:**
- Kiểm tra Kafka brokers có đang chạy không
- Verify bootstrap servers trong config
- Kiểm tra network/firewall

**2. Email not sending:**
- Kiểm tra Mailtrap credentials
- Verify SMTP settings (host, port, auth)
- Xem log để biết lỗi chi tiết

**3. Not registering with Eureka:**
- Kiểm tra Eureka server có đang chạy không
- Verify credentials (eureka/password)
- Kiểm tra network connectivity

**4. Zipkin traces not showing:**
- Kiểm tra Zipkin server tại `localhost:9411`
- Verify sampling probability (should be 1.0)

---

## 12. Kết luận

Notification Service là một microservice đơn giản nhưng hoàn chỉnh với:
- ✅ **Event-Driven Architecture** qua Kafka
- ✅ **Service Discovery** với Eureka
- ✅ **Monitoring** với Actuator, Prometheus
- ✅ **Distributed Tracing** với Zipkin
- ✅ **Testing** với Testcontainers
- ✅ **Containerization** với Docker

Service này demonstrates cách xây dựng một notification system trong microservices architecture với đầy đủ observability và monitoring capabilities.
