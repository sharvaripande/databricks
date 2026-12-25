import logging

from src.reliability.retry import retry
from src.reliability.exceptions import RetryableError
from src.storage.json_file_sink import JsonFileSink
from src.validation.order_event import OrderEvent

logger = logging.getLogger(__name__)


class OrderProcessor:
    """Validates and persists order events."""

    def __init__(self, sink: JsonFileSink) -> None:
        self.sink = sink

    def process(self, event: OrderEvent) -> bool:
        return retry(
            operation=lambda: self.sink.write(event),
            retryable_exceptions=(RetryableError,),
            max_attempts=3,
            base_delay=1,
            max_delay=5,
        )
