"""Base agent class for specialized financial agents."""

from abc import ABC, abstractmethod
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
