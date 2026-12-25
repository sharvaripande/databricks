
import json
import logging
from typing import Any

from confluent_kafka import Producer

from src.validation.order_event import OrderEvent


logger = logging.getLogger(__name__)


class KafkaOrderProducer:
    """Publishes validated order events to Kafka."""

    def __init__(self, bootstrap_servers: str, topic: str) -> None:
        self.topic = topic

        config = {
            "bootstrap.servers": bootstrap_servers,
            "client.id": "order-event-producer",
            "acks": "all",
            "enable.idempotence": True,
            "retries": 5,
        }

        self.producer = Producer(config)

    def _delivery_callback(self, error: Any, message: Any) -> None:
        if error:
            logger.error(
                "Message delivery failed: %s",
                error,
            )
            return

        logger.info(
            "Message delivered: topic=%s partition=%s offset=%s",
            message.topic(),
            message.partition(),
            message.offset(),
        )

    def publish(self, event: OrderEvent) -> None:
        self.producer.produce(
            topic=self.topic,
            key=event.order_id,
            value=event.to_json(),
            callback=self._delivery_callback,
        )

        # Process delivery reports and allow the producer to send data.
        self.producer.poll(0)

    def flush(self) -> None:
        remaining = self.producer.flush(timeout=10)

        if remaining:
            raise TimeoutError(
                f"{remaining} message(s) were not delivered"
            )
