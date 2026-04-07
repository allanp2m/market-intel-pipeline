"""Streaming chat endpoint tests."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_chat_stream_returns_sse(client: AsyncClient):
    """Verify /chat/stream returns text/event-stream content type."""
    with patch("app.agents.base_agent.generate_embedding", new_callable=AsyncMock) as mock_embed, \
         patch("app.agents.base_agent.search_similar", new_callable=AsyncMock) as mock_search:

        mock_embed.return_value = [0.0] * 3072
        mock_search.return_value = [
            {"id": 1, "news_id": 1, "chunk_text": "Test context", "source_type": "news", "distance": 0.1}
        ]

        # Mock the OpenAI streaming response
        async def mock_stream():
            chunk = MagicMock()
            chunk.choices = [MagicMock()]
            chunk.choices[0].delta.content = "Hello world"
            yield chunk

        with patch("app.agents.base_agent.openai_client") as mock_openai:
            mock_openai.chat.completions.create = AsyncMock(return_value=mock_stream())

            resp = await client.post(
                "/api/v1/chat/stream",
                json={"query": "test question"},
            )
            assert resp.status_code == 200
            assert "text/event-stream" in resp.headers["content-type"]
            body = resp.text
            assert "event: metadata" in body
            assert "event: done" in body


@pytest.mark.asyncio
async def test_chat_stream_with_agent(client: AsyncClient):
    """Verify /chat/stream accepts agent parameter."""
    with patch("app.agents.base_agent.generate_embedding", new_callable=AsyncMock) as mock_embed, \
         patch("app.agents.base_agent.search_similar", new_callable=AsyncMock) as mock_search:

        mock_embed.return_value = [0.0] * 3072
        mock_search.return_value = []

        async def mock_stream():
            chunk = MagicMock()
            chunk.choices = [MagicMock()]
            chunk.choices[0].delta.content = "Response"
            yield chunk

        with patch("app.agents.base_agent.openai_client") as mock_openai:
            mock_openai.chat.completions.create = AsyncMock(return_value=mock_stream())

            resp = await client.post(
                "/api/v1/chat/stream",
                json={"query": "oil prices", "agent": "commodities"},
            )
            assert resp.status_code == 200
            assert "commodities" in resp.text
