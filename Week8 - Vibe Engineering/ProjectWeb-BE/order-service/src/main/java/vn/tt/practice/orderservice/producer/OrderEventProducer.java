package vn.tt.practice.orderservice.producer;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

import java.util.Optional;

@Service
@RequiredArgsConstructor
public class OrderEventProducer {
    private final KafkaTemplate<String, String> kafkaTemplate;
    private final ObjectMapper objectMapper;

    public void sendOrderEvent(String orderNumber, String message) {
        String jsonMessage = String.format("{\"orderNumber\":\"%s\", \"message\":\"%s\"}", orderNumber, message);
        kafkaTemplate.send("notificationTopic", jsonMessage);
    }
}