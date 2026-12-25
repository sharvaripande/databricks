import logging

from src.processing.order_processor import OrderProcessor
from src.storage.json_file_sink import JsonFileSink
from src.validation.order_event import OrderEvent

logging.basicConfig(level=logging.INFO)

event = OrderEvent(
    event_id="evt-processor-001",
    order_id="order-processor-001",
    customer_id="customer-001",
    event_type="ORDER_CREATED",
    amount="1500.50",
    event_timestamp="2026-12-25T12:00:00Z",
)

sink = JsonFileSink("data/processor_test.jsonl")

processor = OrderProcessor(sink)

result = processor.process(event)

print(f"Processing result: {result}")
