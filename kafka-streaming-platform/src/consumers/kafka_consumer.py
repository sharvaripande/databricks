
import logging

from confluent_kafka import Consumer, KafkaError, KafkaException
from pydantic import ValidationError

from src.validation.order_event import OrderEvent


logger = logging.getLogger(__name__)


class KafkaOrderConsumer:
    """Consumes and validates order events from Kafka."""

    def __init__(
        self,
        bootstrap_servers: str,
        topic: str,
        group_id: str,
    ) -> None:

        config = {
            "bootstrap.servers": bootstrap_servers,
            "group.id": group_id,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "enable.auto.offset.store": False,
        }

        self.consumer = Consumer(config)
        self.topic = topic

    def _process_message(self, message) -> None:
        event = OrderEvent.model_validate_json(message.value())

        logger.info(
            "Order event processed: event_id=%s order_id=%s "
            "event_type=%s amount=%s partition=%s offset=%s",
            event.event_id,
            event.order_id,
            event.event_type,
            event.amount,
            message.partition(),
            message.offset(),
        )

        # Commit only after successful validation and processing.
        result = self.consumer.commit(
            message=message,
            asynchronous=False,
        )

        for partition in result:
            if partition.error:
                raise KafkaException(partition.error)

        logger.info(
            "Offset committed: partition=%s offset=%s",
            message.partition(),
            message.offset(),
        )

    def run(self) -> None:
        self.consumer.subscribe([self.topic])

        logger.info("Consumer subscribed to topic: %s", self.topic)

        try:
            while True:
                message = self.consumer.poll(timeout=1.0)

                if message is None:
                    continue

                if message.error():
                    if message.error().code() == KafkaError._PARTITION_EOF:
                        continue

                    raise KafkaException(message.error())

                try:
                    self._process_message(message)

                except ValidationError:
                    logger.exception(
                        "Invalid order event. Offset NOT committed: "
                        "partition=%s offset=%s",
                        message.partition(),
                        message.offset(),
                    )
                    # Stop rather than skip a poison message.
                    raise

        except KeyboardInterrupt:
            logger.info("Consumer shutdown requested.")

        finally:
            self.consumer.close()
            logger.info("Consumer closed.")
