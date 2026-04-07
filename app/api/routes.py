"""FastAPI route definitions."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.registry import get_agent, list_agents
from app.core.database import get_db
from app.models.insight import Insight
from app.models.news import News
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.insight import InsightResponse
from app.schemas.news import NewsResponse
from app.services.ingestion_service import get_registry

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "healthy", "agents": list_agents(), "sources": get_registry().list_sources()}


@router.get("/news", response_model=list[NewsResponse])
async def get_news(
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> list[NewsResponse]:
    """Retrieve processed news articles."""
    query = select(News).order_by(News.created_at.desc()).limit(limit)
    if category:
        query = query.where(News.category == category)
    result = await db.execute(query)
    return [NewsResponse.model_validate(row) for row in result.scalars().all()]


@router.get("/insights", response_model=list[InsightResponse])
async def get_insights(
    insight_type: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> list[InsightResponse]:
    """Retrieve generated market insights."""
    query = select(Insight).order_by(Insight.created_at.desc()).limit(limit)
    if insight_type:
        query = query.where(Insight.insight_type == insight_type)
    result = await db.execute(query)
    return [InsightResponse.model_validate(row) for row in result.scalars().all()]


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
) -> ChatResponse:
    """RAG-powered chat endpoint.

    Optionally specify an agent: macro, commodities, equities.
    """
    agent = get_agent(request.agent)
    result = await agent.answer(request.query, db)
    return ChatResponse(**result)


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
) -> StreamingResponse:
    """RAG-powered chat with Server-Sent Events streaming.

    Returns an SSE stream with:
    - event: metadata (sources, agent_used)
    - data: {content: "..."} chunks
    - event: done
    """
    agent = get_agent(request.agent)
    return StreamingResponse(
        agent.answer_stream(request.query, db),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
