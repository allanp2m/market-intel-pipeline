"""Base agent class for specialized financial agents."""

import json
from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import Optional

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import logger
from app.services.embedding_service import generate_embedding, search_similar

settings = get_settings()
openai_client = AsyncOpenAI(api_key=settings.openai_api_key)


class BaseAgent(ABC):
    """Abstract base for domain-specific financial agents."""

    def __init__(self) -> None:
        self.name: str = "base"
        self.system_prompt: str = ""
        self.category_filter: Optional[str] = None

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the agent's system prompt."""
        ...

    async def answer(self, query: str, db: AsyncSession) -> dict:
        """RAG pipeline: embed query → retrieve context → generate answer."""
        query_embedding = await generate_embedding(query)

        results = await search_similar(
            db, query_embedding, top_k=settings.rag_top_k, category_filter=self.category_filter
        )

        context_chunks = [r["chunk_text"] for r in results]
        context = "\n\n---\n\n".join(context_chunks) if context_chunks else "No relevant data found."

        sources = [f"news_id:{r['news_id']}" for r in results]

        try:
            resp = await openai_client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {"role": "system", "content": self.get_system_prompt()},
                    {
                        "role": "user",
                        "content": (
                            f"Context:\n{context}\n\n"
                            f"Question: {query}\n\n"
                            "Answer based on the context provided. If the context is insufficient, say so."
                        ),
                    },
                ],
                temperature=0.4,
                max_tokens=1024,
            )
            answer = resp.choices[0].message.content.strip()
        except Exception as exc:
            logger.error("Agent %s failed: %s", self.name, exc)
            answer = f"I encountered an error processing your request: {exc}"

        return {"answer": answer, "sources": sources, "agent_used": self.name}

    async def _build_rag_context(self, query: str, db: AsyncSession) -> tuple[str, list[str]]:
        """Shared RAG retrieval: embed query, search, return context + sources."""
        query_embedding = await generate_embedding(query)
        results = await search_similar(
            db, query_embedding, top_k=settings.rag_top_k, category_filter=self.category_filter
        )
        context_chunks = [r["chunk_text"] for r in results]
        context = "\n\n---\n\n".join(context_chunks) if context_chunks else "No relevant data found."
        sources = [f"news_id:{r['news_id']}" for r in results]
        return context, sources

    def _build_messages(self, query: str, context: str) -> list[dict]:
        """Build the chat messages list."""
        return [
            {"role": "system", "content": self.get_system_prompt()},
            {
                "role": "user",
                "content": (
                    f"Context:\n{context}\n\n"
                    f"Question: {query}\n\n"
                    "Answer based on the context provided. If the context is insufficient, say so."
                ),
            },
        ]

    async def answer_stream(self, query: str, db: AsyncSession) -> AsyncGenerator[str, None]:
        """RAG pipeline with streaming response via SSE.

        Yields:
            SSE-formatted strings: event metadata, content chunks, and done signal.
        """
        context, sources = await self._build_rag_context(query, db)

        # Send metadata event first
        meta = {"sources": sources, "agent_used": self.name}
        yield f"event: metadata\ndata: {json.dumps(meta)}\n\n"

        try:
            stream = await openai_client.chat.completions.create(
                model=settings.llm_model,
                messages=self._build_messages(query, context),
                temperature=0.4,
                max_tokens=1024,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta if chunk.choices else None
                if delta and delta.content:
                    yield f"data: {json.dumps({'content': delta.content})}\n\n"

        except Exception as exc:
            logger.error("Agent %s streaming failed: %s", self.name, exc)
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

        yield "event: done\ndata: {}\n\n"
