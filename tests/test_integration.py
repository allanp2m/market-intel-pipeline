"""Integration tests — full pipeline and API with real PostgreSQL + pgvector."""

import pytest
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.news import News
from app.models.embedding import Embedding
from app.models.insight import Insight
from app.services.processing_service import process_article, clean_text
from app.services.embedding_service import store_embedding


# --- Pipeline Integration Tests ---

@pytest.mark.asyncio
async def test_process_article_and_store(db_session: AsyncSession):
    """Test silver layer: process an article and persist to DB."""
    raw_article = {
        "title": "<b>Test Article</b>",
        "content": "The Federal Reserve raised rates by 25 basis points.",
        "source": "TestSource",
        "publishedAt": "2026-04-06T10:00:00Z",
    }

    # Clean and create a News record (skip LLM calls for integration test)
    news = News(
        title=clean_text(raw_article["title"]),
        content=clean_text(raw_article["content"]),
        source="TestSource",
        summary="Fed raised rates by 25bps.",
        category="macro",
        entities={"companies": ["Federal Reserve"], "tickers": [], "commodities": []},
    )
    db_session.add(news)
    await db_session.flush()

    assert news.id is not None
    assert news.title == "Test Article"

    # Store a mock embedding
    fake_embedding = [0.1] * 3072
    emb = await store_embedding(db_session, news.id, "Test chunk", fake_embedding)
    assert emb.id is not None
    assert emb.news_id == news.id


@pytest.mark.asyncio
async def test_vector_search(db_session: AsyncSession):
    """Test pgvector cosine similarity search."""
    # Insert a news article + embedding
    news = News(
        title="Oil prices surge",
        content="Crude oil jumped 5% on OPEC cuts.",
        source="Test",
        category="commodities",
    )
    db_session.add(news)
    await db_session.flush()

    embedding_vec = [0.5] * 3072
    await store_embedding(db_session, news.id, "Oil prices surge on OPEC cuts", embedding_vec)
    await db_session.flush()

    # Search with a similar vector
    query_vec = "[" + ",".join(["0.5"] * 3072) + "]"
    result = await db_session.execute(
        text("""
            SELECT e.id, e.chunk_text, e.embedding <=> cast(:qvec as vector) AS distance
            FROM embeddings e
            ORDER BY distance ASC LIMIT 1
        """),
        {"qvec": query_vec},
    )
    row = result.mappings().first()
    assert row is not None
    assert row["distance"] == pytest.approx(0.0, abs=0.01)
    assert "Oil" in row["chunk_text"]


@pytest.mark.asyncio
async def test_insight_creation(db_session: AsyncSession):
    """Test gold layer: create and retrieve insights."""
    from datetime import date

    insight = Insight(
        insight_date=date.today(),
        insight_type="daily_summary",
        title="Daily Summary — Test",
        content="Markets were mixed today with tech leading gains.",
        topics={"categories": ["macro", "equities"]},
    )
    db_session.add(insight)
    await db_session.flush()

    result = await db_session.execute(select(Insight).where(Insight.id == insight.id))
    fetched = result.scalar_one()
    assert fetched.insight_type == "daily_summary"
    assert "tech" in fetched.content


# --- API Integration Tests ---

@pytest.mark.asyncio
async def test_api_health_with_db(api_client):
    """Health endpoint should work with real DB."""
    resp = await api_client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert "sources" in data


@pytest.mark.asyncio
async def test_api_news_empty(api_client):
    """News endpoint should return empty list when no data."""
    resp = await api_client.get("/api/v1/news")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_api_insights_empty(api_client):
    """Insights endpoint should return empty list when no data."""
    resp = await api_client.get("/api/v1/insights")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
