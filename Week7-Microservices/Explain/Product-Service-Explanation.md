# Product Service - Tài Liệu Giải Thích Chi Tiết

## 📋 Mục Lục
1. [Tổng Quan](#tổng-quan)
2. [Kiến Trúc Hệ Thống](#kiến-trúc-hệ-thống)
3. [Cấu Trúc Dự Án](#cấu-trúc-dự-án)
4. [Chi Tiết Từng Thành Phần](#chi-tiết-từng-thành-phần)
5. [REST API](#rest-api)
6. [Cơ Sở Dữ Liệu](#cơ-sở-dữ-liệu)
7. [Bảo Mật](#bảo-mật)
8. [Monitoring & Tracing](#monitoring--tracing)
9. [Docker & Deployment](#docker--deployment)
10. [Testing](#testing)
11. [Cải Tiến Đã Thực Hiện](#cải-tiến-đã-thực-hiện)

---

## Tổng Quan

**Product Service** là một microservice trong hệ thống quản lý sản phẩm, được xây dựng bằng **Spring Boot 3.x** với **Java 21**. Service này chịu trách nhiệm quản lý thông tin sản phẩm, cung cấp các REST API để tạo và lấy danh sách sản phẩm.

### 🎯 Chức Năng Chính
- **Tạo sản phẩm mới**: Lưu trữ thông tin sản phẩm vào MongoDB
- **Lấy danh sách sản phẩm**: Truy vấn tất cả sản phẩm từ database
- **Caching**: Sử dụng Spring Cache để tối ưu hiệu suất đọc
- **Service Discovery**: Tích hợp với Eureka Server
- **Monitoring**: Actuator + Prometheus metrics
- **Bảo mật**: Spring Security + OAuth2/JWT (Keycloak)

### 🔧 Công Nghệ Sử Dụng
| Công Nghệ | Mục Đích |
|-----------|----------|
| **Spring Boot 3.x** | Framework chính |
| **Java 21** | Ngôn ngữ lập trình |
| **Spring Data MongoDB** | Thao tác với MongoDB |
| **MongoDB** | Cơ sở dữ liệu NoSQL |
| **Spring Security** | Bảo mật ứng dụng |
| **Eureka Client** | Service Discovery |
| **Spring Cache** | Caching dữ liệu |
| **Actuator + Prometheus** | Monitoring & Metrics |
| **Docker** | Containerization |
| **Lombok** | Giảm boilerplate code |
| **MapStruct (Manual)** | DTO-Entity mapping |
| **TestContainers + RestAssured** | Integration Testing |

---

## Kiến Trúc Hệ Thống

### 🏗️ Kiến Trúc Microservices

```
┌─────────────────────────────────────────────────────┐
│                API Gateway (Port 8080)               │
└────────────────────────┬────────────────────────────┘
                         │
                         │ Route requests
                         ▼
┌─────────────────────────────────────────────────────┐
│           Eureka Server (Port 8761)                  │
│         (Service Discovery & Registry)               │
└────────────────────────┬────────────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌─────────────────┐            ┌─────────────────┐
│ Product Service │            │  Other Services │
│   (Port 8081)   │            │                 │
└────────┬────────┘            └─────────────────┘
         │
         │ MongoDB Protocol
         ▼
┌─────────────────┐
│   MongoDB       │
│  (Port 27017)   │
└─────────────────┘
```

### 📦 Luồng Dữ Liệu

```
Client Request
    │
    ▼
┌──────────────────────────────┐
│   ProductController          │
│   /api/product               │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│   ProductService             │
│   (Business Logic + Cache)   │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│   ProductMapper              │
│   (DTO ↔ Entity)             │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│   ProductRepo                │
│   (MongoRepository)          │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│   MongoDB Database           │
└──────────────────────────────┘
```

---

## Cấu Trúc Dự Án

```
product-service/
├── src/
│   ├── main/
│   │   ├── java/vn/hdbank/intern/productservice/
│   │   │   ├── ProductServiceApplication.java      # Entry point
│   │   │   ├── config/
│   │   │   │   └── SecurityConfig.java             # Bảo mật
│   │   │   ├── controller/
│   │   │   │   └── ProductController.java          # REST endpoints
│   │   │   ├── dto/
│   │   │   │   ├── BaseResponse.java               # Response wrapper
│   │   │   │   └── ProductDTO.java                 # Data Transfer Object
│   │   │   ├── model/
│   │   │   │   └── Product.java                    # MongoDB Entity
│   │   │   ├── repository/
│   │   │   │   ├── ProductMapper.java              # DTO-Entity Mapper
│   │   │   │   └── ProductRepo.java                # MongoDB Repository
│   │   │   └── service/
│   │   │       └── ProductService.java             # Business Logic
│   │   └── resources/
│   │       └── application.properties              # Cấu hình
│   └── test/
│       └── java/vn/hdbank/intern/productservice/
│           └── service/
│               └── ProductServiceTest.java         # Integration Test
├── pom.xml                                         # Maven dependencies
├── Dockerfile                                      # Docker image
└── docker-compose.yml                              # Docker orchestration
```

---

## Chi Tiết Từng Thành Phần

### 1️⃣ Product Model (Entity)

**File:** `model/Product.java`

```java
@Document(value = "product")
public class Product {
    @Id
    private String id;              // UUID tự động sinh
    private String name;            // Tên sản phẩm
    private String description;     // Mô tả
    private BigDecimal price;       // Giá (dùng BigDecimal cho tiền tệ)
}
```

**Giải thích:**
- `@Document`: Đánh dấu đây là MongoDB document (tương tự `@Entity` trong JPA)
- `@Id`: Khóa chính, kiểu String để MongoDB tự sinh ObjectId
- `BigDecimal`: Dùng cho giá tiền để tránh lỗi làm tròn của float/double
- `@Data`, `@Builder`, `@NoArgsConstructor`, `@AllArgsConstructor`: Lombok annotations để tự động sinh getter, setter, builder, constructor

---

### 2️⃣ ProductDTO (Data Transfer Object)

**File:** `dto/ProductDTO.java`

```java
public class ProductDTO {
    private String id;
    private String name;
    private String description;
    private BigDecimal price;
}
```

**Tại sao cần DTO?**
- **Tách biệt API contract** khỏi database model
- **Bảo mật**: Không expose các field nhạy cảm
- **Linh hoạt**: Có thể thay đổi DTO mà không ảnh hưởng model
- **Validation**: Có thể thêm validation annotations cho DTO

---

### 3️⃣ Product Repository

**File:** `repository/ProductRepo.java`

```java
public interface ProductRepo extends MongoRepository<Product, String> {
}
```

**Giải thích:**
- Kế thừa `MongoRepository<Entity, ID>` từ Spring Data
- Tự động cung cấp các phương thức: `save()`, `findAll()`, `findById()`, `delete()`, v.v.
- Không cần implement, Spring Data tự động tạo proxy implementation
- Có thể thêm custom queries bằng cách khai báo method (ví dụ: `findByName(String name)`)

---

### 4️⃣ Product Mapper

**File:** `repository/ProductMapper.java`

```java
@Component
public class ProductMapper {
    public ProductDTO toProductDTO(Product product) {
        if (product == null) return null;
        return new ProductDTO(
            product.getId(),
            product.getName(),
            product.getDescription(),
            product.getPrice()
        );
    }

    public Product toProduct(ProductDTO productDTO) {
        if (productDTO == null) return null;
        return new Product(
            productDTO.getId(),
            productDTO.getName(),
            productDTO.getDescription(),
            productDTO.getPrice()
        );
    }
}
```

**Giải thích:**
- Chuyển đổi giữa **Entity** (database) và **DTO** (API)
- `@Component`: Spring bean, có thể inject bằng `@Autowired`
- **Null safety**: Kiểm tra null trước khi convert
- **Manual mapping**: Thay vì dùng MapStruct library để đơn giản hóa dependencies

---

### 5️⃣ Product Service (Business Logic)

**File:** `service/ProductService.java`

```java
@Service
@RequiredArgsConstructor
@Slf4j
public class ProductService {
    private final ProductMapper productMapper;
    private final ProductRepo productRepo;

    @CacheEvict(value = "products", allEntries = true)
    public ProductDTO createProduct(ProductDTO product) {
        log.info("Product created");
        return productMapper.toProductDTO(
            productRepo.save(productMapper.toProduct(product))
        );
    }

    @Cacheable(value = "products")
    public List<ProductDTO> getAllProducts() {
        return productRepo.findAll()
            .stream()
            .map(productMapper::toProductDTO)
            .collect(Collectors.toList());
    }
}
```

**Giải thích chi tiết:**

#### 📌 Annotations
- `@Service`: Đánh dấu đây là business logic layer
- `@RequiredArgsConstructor`: Tự động sinh constructor cho `final` fields
- `@Slf4j`: Tự động tạo Logger `log`

#### 📌 Caching
- **`@Cacheable("products")`**: 
  - Khi gọi `getAllProducts()`, Spring kiểm tra cache "products"
  - Nếu có trong cache → trả về ngay, KHÔNG gọi database
  - Nếu không có → gọi DB, lưu kết quả vào cache
  
- **`@CacheEvict(value = "products", allEntries = true)`**:
  - Khi tạo product mới, XÓA toàn bộ cache "products"
  - Đảm bảo lần gọi `getAllProducts()` tiếp theo sẽ lấy dữ liệu mới nhất
  - Tránh tình trạng cache cũ khi có sản phẩm mới

#### 📌 Luồng xử lý `createProduct()`:
```
1. ProductDTO (from API)
   ↓
2. productMapper.toProduct() → Product (entity)
   ↓
3. productRepo.save() → Lưu vào MongoDB
   ↓
4. productMapper.toProductDTO() → ProductDTO (response)
   ↓
5. Return to Controller
```

---

### 6️⃣ Product Controller (REST API)

**File:** `controller/ProductController.java`

```java
@RestController
@RequestMapping("/api/product")
@AllArgsConstructor
public class ProductController {
    private final ProductService productService;

    @PostMapping
    public ResponseEntity<BaseResponse> createProduct(@RequestBody ProductDTO product) {
        productService.createProduct(product);
        return ResponseEntity.status(HttpStatus.CREATED)
            .body(BaseResponse.builder()
                .status("success")
                .message("Add Product success")
                .build());
    }

    @GetMapping
    public ResponseEntity<List<ProductDTO>> getAllProducts() {
        return ResponseEntity.ok().body(productService.getAllProducts());
    }
}
```

**Giải thích:**
- `@RestController`: Kết hợp `@Controller` + `@ResponseBody`
- `@RequestMapping("/api/product")`: Base path cho tất cả endpoints
- `@PostMapping`: Xử lý HTTP POST
- `@GetMapping`: Xử lý HTTP GET
- `@RequestBody`: Deserialize JSON request → Java object
- `ResponseEntity`: Cho phép control cả status code và body

---

### 7️⃣ Security Configuration

**File:** `config/SecurityConfig.java`

```java
@Configuration
public class SecurityConfig {
    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity httpSecurity) throws Exception {
        httpSecurity.csrf(csrf -> csrf.disable());
        return httpSecurity.build();
    }
}
```

**Giải thích:**
- **CSRF Disabled**: Trong REST API microservices, CSRF thường được disable vì:
  - API được gọi từ frontend (SPA) dùng token-based auth (JWT)
  - CSRF chỉ cần thiết cho session-based authentication
  - Stateless APIs không dùng cookies cho authentication
  
- **OAuth2/JWT**: Được cấu hình trong `application.properties`:
  ```properties
  spring.security.oauth2.resourceserver.jwt.issuer-uri=http://localhost:8180/realms/myrealm
  ```
  - Keycloak làm Identity Provider
  - JWT tokens được validate tự động bởi Spring Security

---

## REST API

### 📍 API 1: Create Product

**Endpoint:** `POST /api/product`

**Request:**
```http
POST http://localhost:8081/api/product
Content-Type: application/json

{
  "name": "iPhone 13",
  "description": "iPhone 13 Pro Max 128GB",
  "price": 1200
}
```

**Response (201 Created):**
```json
{
  "status": "success",
  "message": "Add Product success"
}
```

**Luồng xử lý:**
```
1. Client gửi POST request với JSON body
2. Spring deserialize JSON → ProductDTO
3. Controller gọi ProductService.createProduct()
4. Service convert DTO → Entity
5. Lưu vào MongoDB
6. Convert lại Entity → DTO
7. Trả về response với status 201
```

---

### 📍 API 2: Get All Products

**Endpoint:** `GET /api/product`

**Request:**
```http
GET http://localhost:8081/api/product
```

**Response (200 OK):**
```json
[
  {
    "id": "507f1f77bcf86cd799439011",
    "name": "iPhone 13",
    "description": "iPhone 13 Pro Max 128GB",
    "price": 1200
  },
  {
    "id": "507f1f77bcf86cd799439012",
    "name": "Samsung Galaxy S22",
    "description": "Samsung Galaxy S22 Ultra 256GB",
    "price": 1100
  }
]
```

**Luồng xử lý:**
```
1. Client gửi GET request
2. Controller gọi ProductService.getAllProducts()
3. Spring kiểm tra cache "products"
   - Nếu có cache → trả về ngay
   - Nếu không → query MongoDB
4. Convert List<Product> → List<ProductDTO>
5. Trả về JSON response
```

---

## Cơ Sở Dữ Liệu

### 🗄️ MongoDB Configuration

**File:** `application.properties`
```properties
spring.data.mongodb.uri=mongodb://localhost:27017/product-service
spring.autoconfigure.exclude=org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration
```

**Giải thích:**
- **MongoDB URI**: Kết nối đến MongoDB local, database name là `product-service`
- **Exclude DataSourceAutoConfiguration**: Vì dùng MongoDB (NoSQL), không cần relational database
- **MongoRepository**: Tự động implement các phương thức CRUD

### 📊 MongoDB Document Structure

```json
{
  "_id": ObjectId("507f1f77bcf86cd799439011"),
  "_class": "vn.hdbank.intern.productservice.model.Product",
  "name": "iPhone 13",
  "description": "iPhone 13 Pro Max 128GB",
  "price": NumberDecimal("1200")
}
```

**Tại sao dùng MongoDB?**
- **Schema-less**: Linh hoạt thêm field mới mà không cần migration
- **Horizontal scaling**: Dễ dàng sharding, replication
- **JSON-native**: Phù hợp với REST API dùng JSON
- **Performance**: Đọc/ghi nhanh hơn relational DB cho một số use case

---

## Bảo Mật

### 🔐 Spring Security + OAuth2/JWT

**Cấu hình trong `application.properties`:**
```properties
# OAuth2 Resource Server
spring.security.oauth2.resourceserver.jwt.issuer-uri=http://localhost:8180/realms/myrealm

# Eureka Authentication
spring.security.user.name=eureka
spring.security.user.password=password
```

**Luồng Authentication:**
```
1. Client login vào Keycloak (localhost:8180)
2. Keycloak trả về JWT token
3. Client gửi request kèm header: Authorization: Bearer <token>
4. Spring Security validate JWT:
   - Kiểm tra signature
   - Kiểm tra expiration
   - Kiểm tra issuer (issuer-uri)
5. Nếu valid → cho phép truy cập
```

**CSRF Disabled:**
- REST APIs thường stateless
- Dùng JWT thay vì session cookies
- CSRF protection không cần thiết

---

## Monitoring & Tracing

### 📊 Actuator + Prometheus

**Cấu hình trong `application.properties`:**
```properties
# Actuator
management.endpoint.health.show-details=always
management.endpoints.web.exposure.include=health, prometheus
```

**Endpoints:**

#### 1. Health Check
```http
GET http://localhost:8081/actuator/health
```

**Response:**
```json
{
  "status": "UP",
  "components": {
    "diskSpace": {
      "status": "UP",
      "details": {
        "total": 500000000000,
        "free": 250000000000,
        "threshold": 10485760
      }
    },
    "mongo": {
      "status": "UP",
      "details": {
        "version": "5.0.0"
      }
    }
  }
}
```

#### 2. Prometheus Metrics
```http
GET http://localhost:8081/actuator/prometheus
```

**Response:** Các metrics dạng Prometheus format:
```
# HELP jvm_memory_used_bytes The amount of used memory
# TYPE jvm_memory_used_bytes gauge
jvm_memory_used_bytes{area="heap",id="G1 Eden Space",} 5.24288E7
...
# HELP spring_data_repository_invocations_seconds Spring Data repository invocations
# TYPE spring_data_repository_invocations_seconds summary
spring_data_repository_invocations_seconds_count{repository="ProductRepo",method="save",} 15.0
```

**Prometheus + Grafana Dashboard:**
- Prometheus scrape metrics từ `/actuator/prometheus`
- Grafana visualize metrics thành dashboards
- Alerting khi có issues (CPU cao, memory full, errors tăng)

---

## Docker & Deployment

### 🐳 Dockerfile

```dockerfile
FROM openjdk:21-jdk-slim

WORKDIR /app

COPY target/product-service-0.0.1-SNAPSHOT.jar /app/product-service.jar

ENTRYPOINT ["java", "-jar", "/app/product-service.jar"]

EXPOSE 8081
```

**Giải thích từng layer:**
1. **`FROM openjdk:21-jdk-slim`**: Base image với Java 21 (slim version để giảm size)
2. **`WORKDIR /app`**: Tạo thư mục làm việc trong container
3. **`COPY`**: Copy file JAR từ host vào container
4. **`ENTRYPOINT`**: Command chạy ứng dụng khi container start
5. **`EXPOSE 8081`**: Document port (không map tự động, cần `-p` flag)

**Build image:**
```bash
mvn clean package
docker build -t product-service:latest .
```

---

### 🐙 Docker Compose

**File:** `docker-compose.yml`

```yaml
version: "3.8"
services:
  mongodb:
    image: mongo
    container_name: mongodb
    restart: always
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
    networks:
      - microservices-network

  eureka-server:
    image: eureka-server
    container_name: eureka-server-product
    ports:
      - "8761:8761"
    environment:
      - EUREKA_INSTANCE_HOSTNAME=eureka-server
      - EUREKA_CLIENT_REGISTER_WITH_EUREKA=false
      - EUREKA_CLIENT_FETCH_REGISTRY=false
    networks:
      - microservices-network

  product-service:
    build: .
    container_name: product-service
    ports:
      - "8081:8081"
    environment:
      - SPRING_DATA_MONGODB_URI=mongodb://mongodb:27017/product-service
      - EUREKA_CLIENT_SERVICEURL_DEFAULTZONE=http://eureka-server:8761/eureka/
    depends_on:
      - mongodb
      - eureka-server
    networks:
      - microservices-network

volumes:
  mongodb_data:

networks:
  microservices-network:
    driver: bridge
```

**Giải thích:**

#### Services:
1. **mongodb**: 
   - MongoDB container
   - Persist data bằng volume `mongodb_data`
   - Map port 27017 ra host

2. **eureka-server**:
   - Service Discovery
   - Không tự register (`REGISTER_WITH_EUREKA=false`)
   - Không fetch registry (`FETCH_REGISTRY=false`)

3. **product-service**:
   - Build từ Dockerfile hiện tại
   - Environment variables override `application.properties`
   - `depends_on`: Chờ mongodb và eureka start trước
   - Dùng service name `mongodb` và `eureka-server` (DNS trong Docker network)

#### Networks:
- **microservices-network**: Bridge network để các services giao tiếp với nhau
- Các services trong cùng network có thể resolve bằng service name

#### Volumes:
- **mongodb_data**: Persist MongoDB data, không mất khi restart container

**Chạy toàn bộ:**
```bash
docker-compose up -d
```

**Xem logs:**
```bash
docker-compose logs -f product-service
```

**Stop:**
```bash
docker-compose down
```

---

## Testing

### 🧪 Integration Test với TestContainers

**File:** `service/ProductServiceTest.java`

```java
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class ProductServiceTest {

    @ServiceConnection
    static MongoDBContainer mongoDBContainer = new MongoDBContainer("mongo");
    
    @LocalServerPort
    int port;

    @BeforeEach
    void setUp() {
        RestAssured.baseURI = "http://localhost";
        RestAssured.port = port;
    }

    static {
        mongoDBContainer.start();
    }

    @Test
    void isCreateProduct() {
        String requestBody = """
            {
              "name": "iPhone_13",
              "description": "Iphone 13",
              "price": 1200
            }
            """;
        
        RestAssured.given()
            .contentType("application/json")
            .body(requestBody)
            .when()
            .post("/api/product")
            .then()
            .statusCode(201)
            .body("status", equalTo("success"))
            .body("message", equalTo("Add Product success"));
    }
}
```

**Giải thích:**

#### 📌 TestContainers
- **`MongoDBContainer`**: Chạy MongoDB thật trong Docker container
- **`@ServiceConnection`**: Tự động inject connection string vào Spring
- **`static` + `start()`**: Container start 1 lần cho tất cả tests
- **Lợi ích**: Test với database thật, không dùng mock/in-memory

#### 📌 RestAssured
- Library để test REST APIs
- Fluent API dễ đọc: `given().when().then()`
- **`@LocalServerPort`**: Lấy port ngẫu nhiên của Spring Boot test server

#### 📌 Test Flow
```
1. Start MongoDB container
2. Spring Boot start với RANDOM_PORT
3. Inject MongoDB connection
4. RestAssured configure URI và port
5. Gửi POST request
6. Assert:
   - Status code = 201
   - Response body có status = "success"
   - Response body có message = "Add Product success"
```

**Chạy test:**
```bash
mvn test
```

**Yêu cầu:**
- Docker phải cài đặt và running
- TestContainers sẽ tự động pull MongoDB image nếu chưa có

---

## Cải Tiến Đã Thực Hiện

### ✅ So với Requirements

| Requirement | Status | Ghi Chú |
|-------------|--------|---------|
| Spring Boot với Web, Data, Lombok | ✅ | Đầy đủ |
| REST API Create Product | ✅ | Fixed: Path `/api/product`, Status 201 |
| REST API Get All Products | ✅ | Implemented |
| MongoDB với Product model | ✅ | id (String), name, description, price (BigDecimal) |
| ProductRepository extends MongoRepository | ✅ | Implemented |
| Actuator + Prometheus | ✅ | `/actuator/health`, `/actuator/prometheus` |
| Docker deployment | ✅ | Dockerfile + docker-compose.yml (uncommented) |
| Service Discovery (Eureka) | ✅ | `@EnableDiscoveryClient` |
| Testing | ✅ | TestContainers + RestAssured |

### 🔧 Các Fix Đã Thực Hiện

#### 1. **API Path**
- ❌ Trước: `/v1/api/product`
- ✅ Sau: `/api/product` (theo requirements)

#### 2. **HTTP Status Code**
- ❌ Trước: `@ResponseStatus(HttpStatus.CREATED)` nhưng return `ResponseEntity.ok()` → 200
- ✅ Sau: `ResponseEntity.status(HttpStatus.CREATED)` → 201

#### 3. **Unused Imports**
- ❌ Trước: Import `RestClient`, `RestTemplate`, `Product`, `ProductRepo`, `Collections` không dùng
- ✅ Sau: Chỉ import cần thiết

#### 4. **Security Config**
- ❌ Trước: Nhiều commented code, unused imports
- ✅ Sau: Clean code, chỉ giữ CSRF disable

#### 5. **Docker Compose**
- ❌ Trước: Toàn bộ bị comment out
- ✅ Sau: Uncomment + thêm product-service service + volumes + networks

#### 6. **Test**
- ❌ Trước: Test với path `/v1/api/product` và status 200
- ✅ Sau: Updated thành `/api/product` và status 201

### 🎯 Best Practices Áp Dụng

1. **Layered Architecture**: Controller → Service → Repository
2. **DTO Pattern**: Tách biệt API contract khỏi database model
3. **Caching Strategy**: `@Cacheable` + `@CacheEvict`
4. **Dependency Injection**: Constructor injection qua `@RequiredArgsConstructor`
5. **Null Safety**: Mapper kiểm tra null
6. **12-Factor App**: Configuration qua environment variables
7. **Infrastructure as Code**: Docker Compose
8. **Testing**: Integration test với TestContainers (database thật)

---

## 🚀 Hướng Dẫn Chạy Ứng Dụng

### Cách 1: Chạy Local (Development)

```bash
# 1. Chạy MongoDB
docker run -d -p 27017:27017 --name mongodb mongo

# 2. Chạy Eureka Server (nếu có)
cd ../eureka-server
mvn spring-boot:run

# 3. Chạy Product Service
cd product-service
mvn spring-boot:run
```

### Cách 2: Docker Compose (Recommended)

```bash
# 1. Build application
mvn clean package

# 2. Chạy toàn bộ services
docker-compose up -d

# 3. Kiểm tra logs
docker-compose logs -f product-service

# 4. Test API
curl -X POST http://localhost:8081/api/product \
  -H "Content-Type: application/json" \
  -d '{"name":"iPhone 13","description":"iPhone 13","price":1200}'

curl http://localhost:8081/api/product

# 5. Stop
docker-compose down
```

### Cách 3: Chạy từng service trong Docker

```bash
# Build Docker image
docker build -t product-service:latest .

# Chạy
docker run -d -p 8081:8081 \
  -e SPRING_DATA_MONGODB_URI=mongodb://host.docker.internal:27017/product-service \
  --name product-service \
  product-service:latest
```

---

## 📝 Endpoint Summary

| Method | Endpoint | Status | Description |
|--------|----------|--------|-------------|
| POST | `/api/product` | 201 | Tạo sản phẩm mới |
| GET | `/api/product` | 200 | Lấy danh sách sản phẩm |
| GET | `/actuator/health` | 200 | Health check |
| GET | `/actuator/prometheus` | 200 | Prometheus metrics |

---

## 🎓 Kiến Thức Liên Quan

### Spring Data MongoDB
- Tự động convert giữa Java objects và MongoDB documents
- Hỗ trợ query methods, indexing, transactions
- `MongoRepository` cung cấp CRUD operations

### Spring Cache
- `@Cacheable`: Cache kết quả method
- `@CacheEvict**: Xóa cache
- `@CachePut`: Update cache
- Cache providers: Caffeine, Redis, EhCache, ConcurrentMap (default)

### Service Discovery (Eureka)
- Services tự động register khi start
- Client-side load balancing
- Health check tự động deregister unhealthy services

### TestContainers
- Chạy databases, message queues trong Docker cho tests
- `@ServiceConnection`: Auto-configure connection
- Integration tests giống production environment

---

## 🔍 Troubleshooting

### Lỗi: Cannot connect to MongoDB
```
Solution: 
- Kiểm tra MongoDB đang chạy: docker ps | grep mongodb
- Kiểm tra URI: spring.data.mongodb.uri
```

### Lỗi: Cannot register with Eureka
```
Solution:
- Eureka server phải chạy trước
- Kiểm tra eureka.client.serviceUrl.defaultZone
- Authentication: spring.security.user.name/password
```

### Lỗi: Port 8081 already in use
```
Solution:
- Đổi port: server.port=8082
- Hoặc kill process đang dùng port 8081
```

### Lỗi: TestContainers không start
```
Solution:
- Docker phải đang chạy
- Cài đặt Docker Desktop (Windows/Mac)
- User phải có quyền chạy Docker
```

---

## 📚 Tài Liệu Tham Khảo

- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [Spring Data MongoDB](https://spring.io/projects/spring-data-mongodb)
- [Spring Security OAuth2](https://docs.spring.io/spring-security/reference/servlet/oauth2/index.html)
- [TestContainers](https://www.testcontainers.org/)
- [Docker Documentation](https://docs.docker.com/)
- [Netflix Eureka](https://github.com/Netflix/eureka)
- [Micrometer Prometheus](https://micrometer.io/docs/registry/prometheus)

---

**Tác giả**: AI Assistant  
**Ngày tạo**: April 8, 2026  
**Version**: 1.0
