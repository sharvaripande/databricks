import logging

from src.processing.order_processor import OrderProcessor
from src.reliability.exceptions import TransientStorageError
from src.validation.order_event import OrderEvent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)


class UnstableSink:
    """Simulates temporary storage failures."""

    def __init__(self) -> None:
        self.attempts = 0

    def write(self, event: OrderEvent) -> bool:
        self.attempts += 1

        if self.attempts <= 2:
            raise TransientStorageError(
                f"Simulated storage failure: attempt {self.attempts}"
            )

        print(f"Event persisted: {event.event_id}")
        return True


def main() -> None:
    event = OrderEvent(
        event_id="evt-retry-001",
        order_id="order-retry-001",
        customer_id="customer-001",
        event_type="ORDER_CREATED",
        amount="1500.50",
        event_timestamp="2026-12-25T12:00:00Z",
    )

    sink = UnstableSink()
    processor = OrderProcessor(sink)

    result = processor.process(event)

    print(f"Processing result: {result}")
    print(f"Total attempts: {sink.attempts}")


if __name__ == "__main__":
    main()
