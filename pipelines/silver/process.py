"""Silver flow — cleaning, enrichment, embedding generation."""

import asyncio
import json
from pathlib import Path

from prefect import flow, task

from app.core.database import async_session_factory
from app.core.logging import logger
from app.models.news import News
from app.services.embedding_service import generate_embedding, store_embedding
from app.services.processing_service import process_article

BRONZE_DIR = Path("data/bronze")


@task(name="load_bronze_data")
async def load_bronze_data() -> list[dict]:
    """Load the most recent bronze data file."""
    files = sorted(BRONZE_DIR.glob("news_*.json"), reverse=True)
    if not files:
        logger.warning("No bronze data files found")
        return []
    data = json.loads(files[0].read_text(encoding="utf-8"))
    logger.info("Loaded %d articles from %s", len(data), files[0].name)
    return data


@task(name="process_and_store_article", retries=1)
async def process_and_store_article(article: dict) -> int | None:
    """Process a single article and store in silver layer."""
    processed = await process_article(article)

    async with async_session_factory() as db:
        news = News(**{k: v for k, v in processed.items() if k != "raw_response"})
        news.raw_response = processed["raw_response"]
        db.add(news)
        await db.flush()

        # Generate and store embedding
        embed_text = f"{processed['title']}. {processed['summary'] or processed['content'][:500]}"
        embedding = await generate_embedding(embed_text)
        await store_embedding(db, news.id, embed_text, embedding)

        await db.commit()
        logger.info("Processed article: %s (id=%d)", news.title[:60], news.id)
        return news.id


@flow(name="silver_flow", log_prints=True)
async def silver_flow() -> list[int]:
    """Silver pipeline: clean, enrich, embed, and store articles."""
    logger.info("Starting silver processing flow")
    articles = await load_bronze_data()

    results = []
    for article in articles:
        news_id = await process_and_store_article(article)
        if news_id:
            results.append(news_id)

    # Save processed IDs to silver data dir
    silver_dir = Path("data/silver")
    silver_dir.mkdir(parents=True, exist_ok=True)
    (silver_dir / "processed_ids.json").write_text(
        json.dumps(results), encoding="utf-8"
    )

    logger.info("Silver flow complete — %d articles processed", len(results))
    return results


if __name__ == "__main__":
    asyncio.run(silver_flow())
