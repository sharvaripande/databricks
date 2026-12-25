
import logging

from src.producers.kafka_producer import KafkaOrderProducer
from src.validation.order_event import OrderEvent


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)


def main() -> None:
    producer = KafkaOrderProducer(
        bootstrap_servers="localhost:9092",
        topic="orders",
    )

    event = OrderEvent(
        event_id="evt-003",
        order_id="ORD-1003",
        customer_id="CUST-103",
        event_type="ORDER_CREATED",
        amount="2500.75",
        event_timestamp="2026-12-25T15:00:00Z",
    )

    try:
        producer.publish(event)
        producer.flush()
        print("Producer execution completed.")

    finally:
        producer.flush()

if __name__ == "__main__":
    main()
