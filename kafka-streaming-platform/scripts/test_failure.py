
import logging
import sys

from confluent_kafka import Consumer, KafkaError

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
        "group.id": "order-failure-test-group",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "enable.auto.offset.store": False,
    })

    sink = JsonFileSink("data/processed_orders_idempotent.jsonl")

    consumer.subscribe(["orders"])

    try:
        while True:
            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue
                raise RuntimeError(message.error())

            event = OrderEvent.model_validate_json(message.value())

            # Business operation succeeds first.
            sink.write(event)

            # Simulate application crash before offset commit.
            logger.error(
                "SIMULATED CRASH before offset commit: "
                "partition=%s offset=%s",
                message.partition(),
                message.offset(),
            )

            sys.exit(1)

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
