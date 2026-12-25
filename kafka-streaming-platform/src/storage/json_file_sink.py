
import json
import logging
from pathlib import Path

from src.validation.order_event import OrderEvent


logger = logging.getLogger(__name__)


class JsonFileSink:
    """JSONL sink with event_id-based duplicate protection."""

    def __init__(self, file_path: str) -> None:
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        self.processed_event_ids: set[str] = set()
        self._load_existing_events()

    def _load_existing_events(self) -> None:
        if not self.file_path.exists():
            return

        with self.file_path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    record = json.loads(line)
                    self.processed_event_ids.add(record["event_id"])

        logger.info(
            "Loaded %s previously processed event IDs",
            len(self.processed_event_ids),
        )

    def write(self, event: OrderEvent) -> bool:
        if event.event_id in self.processed_event_ids:
            logger.warning(
                "Duplicate event skipped: event_id=%s",
                event.event_id,
            )
            return False

        with self.file_path.open("a", encoding="utf-8") as file:
            file.write(
                json.dumps(event.model_dump(mode="json")) + "\n"
            )
            file.flush()

        self.processed_event_ids.add(event.event_id)

        logger.info(
            "Event written to sink: event_id=%s",
            event.event_id,
        )

        return True
