"""News schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NewsBase(BaseModel):
    title: str
    content: str
    source: str
    published_at: Optional[datetime] = None


class NewsResponse(NewsBase):
    id: int
    summary: Optional[str] = None
    category: Optional[str] = None
    entities: Optional[dict] = None
    created_at: datetime

    model_config = {"from_attributes": True}
