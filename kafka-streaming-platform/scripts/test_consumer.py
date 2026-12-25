
import logging

from src.consumers.kafka_consumer import KafkaOrderConsumer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)


def main() -> None:
    consumer = KafkaOrderConsumer(
        bootstrap_servers="localhost:9092",
        topic="orders",
        group_id="order-processing-group",
    )

    consumer.run()


if __name__ == "__main__":
    main()
