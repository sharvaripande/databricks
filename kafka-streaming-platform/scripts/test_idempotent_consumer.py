
import logging

from confluent_kafka import Consumer, KafkaError, KafkaException

from src.storage.json_file_sink import JsonFileSink
from src.validation.order_event import OrderEvent


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

logger = logging.getLogger(__name__)


def main() -> None:
    consumer = Consumer({
        "bootstrap.servers": "localhost:9092",
        "group.id": "order-idempotent-group",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "enable.auto.offset.store": False,
    })

    sink = JsonFileSink("data/processed_orders_idempotent.jsonl")

    consumer.subscribe(["orders"])

    try:
        logger.info("Waiting for order events")

        while True:
            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue
                raise KafkaException(message.error())

            event = OrderEvent.model_validate_json(message.value())

            # Write or safely skip an already processed event.
            sink.write(event)

            # Commit only after the sink operation succeeds.
            result = consumer.commit(
                message=message,
                asynchronous=False,
            )

            for partition in result:
                if partition.error:
                    raise KafkaException(partition.error)

            logger.info(
                "Processing complete: event_id=%s partition=%s offset=%s",
                event.event_id,
                message.partition(),
                message.offset(),
            )

    except KeyboardInterrupt:
        logger.info("Shutdown requested")

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
