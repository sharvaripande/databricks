
from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class OrderEvent(BaseModel):
    """Validated event representing an order lifecycle change."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    event_id: str = Field(min_length=1)
    order_id: str = Field(min_length=1)
    customer_id: str = Field(min_length=1)

    event_type: Literal[
        "ORDER_CREATED",
        "ORDER_UPDATED",
        "ORDER_CANCELLED",
    ]

    amount: Decimal = Field(gt=0)

    event_timestamp: datetime

    @field_validator("event_timestamp")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("event_timestamp must include a timezone")
        return value

    def to_json(self) -> str:
        """Serialize the validated event to JSON."""
        return self.model_dump_json()
