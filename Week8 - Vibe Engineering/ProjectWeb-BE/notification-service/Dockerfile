# Chọn image base (sử dụng JRE image)
FROM eclipse-temurin:21-jre-alpine

# Thiết lập thư mục làm việc trong container
WORKDIR /app

# Sao chép file jar vào container
COPY target/notification-service-0.0.1-SNAPSHOT.jar /app/notification-service.jar

# Chạy ứng dụng khi container bắt đầu
ENTRYPOINT ["java", "-jar", "/app/notification-service.jar"]

# Cấu hình cổng mà ứng dụng sẽ lắng nghe
EXPOSE 8084