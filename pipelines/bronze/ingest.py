"""Bronze flow — raw data ingestion."""

import asyncio

from prefect import flow, task

from app.core.logging import logger
from app.services.ingestion_service import fetch_news


@task(name="fetch_financial_news", retries=2, retry_delay_seconds=30)
async def fetch_financial_news_task() -> list[dict]:
    """Prefect task: fetch raw news articles."""
    return await fetch_news(query="financial markets economy stocks")


@flow(name="bronze_flow", log_prints=True)
async def bronze_flow() -> list[dict]:
    """Bronze pipeline: ingest raw financial news data."""
    logger.info("Starting bronze ingestion flow")
    articles = await fetch_financial_news_task()
    logger.info("Bronze flow complete — %d articles ingested", len(articles))
    return articles


if __name__ == "__main__":
    asyncio.run(bronze_flow())
