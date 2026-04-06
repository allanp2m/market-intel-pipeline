"""Chat schemas."""

from typing import Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    agent: Optional[str] = Field(None, description="Agent: macro, commodities, equities")


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []
    agent_used: Optional[str] = None
