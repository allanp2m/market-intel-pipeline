"""Embedding generation and vector search service."""

from typing import Optional

import numpy as np
from openai import AsyncOpenAI
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import logger
from app.models.embedding import EMBEDDING_DIM, Embedding

settings = get_settings()
openai_client = AsyncOpenAI(api_key=settings.openai_api_key)


async def generate_embedding(text_input: str) -> list[float]:
    """Generate an embedding vector for the given text."""
    try:
        resp = await openai_client.embeddings.create(
            model=settings.embedding_model,
            input=text_input[:8000],
        )
        return resp.data[0].embedding
    except Exception as exc:
        logger.error("Embedding generation failed: %s", exc)
        return [0.0] * EMBEDDING_DIM


async def store_embedding(
    db: AsyncSession,
    news_id: int,
    chunk_text: str,
    embedding: list[float],
    source_type: str = "news",
) -> Embedding:
    """Persist an embedding to the database."""
    record = Embedding(
        news_id=news_id,
        chunk_text=chunk_text,
        source_type=source_type,
        embedding=embedding,
    )
    db.add(record)
    await db.flush()
    return record


async def search_similar(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 5,
    category_filter: Optional[str] = None,
) -> list[dict]:
    """Find top-k most similar embeddings using cosine distance.

    Args:
        db: Database session.
        query_embedding: Query vector.
        top_k: Number of results.
        category_filter: Optional category to filter by.

    Returns:
        List of dicts with chunk_text, news_id, and distance.
    """
    embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"

    sql = """
        SELECT e.id, e.news_id, e.chunk_text, e.source_type,
               e.embedding <=> cast(:qvec as vector) AS distance
        FROM embeddings e
    """
    params: dict = {"qvec": embedding_str, "limit": top_k}

    if category_filter:
        sql += " JOIN news n ON n.id = e.news_id WHERE n.category = :cat"
        params["cat"] = category_filter

    sql += " ORDER BY distance ASC LIMIT :limit"

    result = await db.execute(text(sql), params)
    rows = result.mappings().all()

    return [
        {
            "id": row["id"],
            "news_id": row["news_id"],
            "chunk_text": row["chunk_text"],
            "source_type": row["source_type"],
            "distance": float(row["distance"]),
        }
        for row in rows
    ]
