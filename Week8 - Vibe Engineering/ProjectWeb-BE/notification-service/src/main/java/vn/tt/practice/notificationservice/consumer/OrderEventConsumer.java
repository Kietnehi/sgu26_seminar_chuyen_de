package vn.tt.practice.notificationservice.consumer;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Service;
import vn.tt.practice.notificationservice.dto.OrderPlacedEvent;
import vn.tt.practice.notificationservice.service.EmailService;

@RequiredArgsConstructor
@Service
@Slf4j
public class OrderEventConsumer {

    private final EmailService emailService;
    private final ObjectMapper objectMapper;

    @KafkaListener(topics = "notificationTopic", groupId = "notification-group")
    public void listen(String rawJson) {
        try {
            OrderPlacedEvent event = objectMapper.readValue(rawJson, OrderPlacedEvent.class);

            log.info("📩 Received notification for Order: {}", event.getOrderNumber());
            log.info("Message: {}", event.getMessage());

            // Giả lập gửi email xác nhận đơn hàng
            String simulatedEmail = "customer@example.com";
            emailService.sendEmail(simulatedEmail, 
                "Order Confirmation - " + event.getOrderNumber(), 
                "Your order " + event.getOrderNumber() + " has been placed successfully: " + event.getMessage());

        } catch (Exception e) {
            log.error("❌ Failed to process notification message", e);
        }
    }

}