from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class RawEvent(BaseModel):
    event_time: datetime
    user_id: str = Field(min_length=1)
    event_name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    amount: float
