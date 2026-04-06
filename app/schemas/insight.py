"""Insight schemas."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class InsightResponse(BaseModel):
    id: int
    insight_date: date
    insight_type: str
    title: str
    content: str
    topics: Optional[dict] = None
    created_at: datetime

    model_config = {"from_attributes": True}
