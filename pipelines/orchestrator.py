"""Full pipeline orchestrator — runs bronze → silver → gold sequentially."""

import asyncio

from prefect import flow

from app.core.logging import logger
from pipelines.bronze.ingest import bronze_flow
from pipelines.gold.insights import gold_flow
from pipelines.silver.process import silver_flow


@flow(name="full_pipeline", log_prints=True)
async def full_pipeline() -> dict:
    """Execute the complete Medallion pipeline."""
    logger.info("=== Starting full pipeline ===")

    articles = await bronze_flow()
    logger.info("Bronze complete: %d articles", len(articles))

    processed_ids = await silver_flow()
    logger.info("Silver complete: %d processed", len(processed_ids))

    insights = await gold_flow()
    logger.info("Gold complete: %d insights", len(insights))

    logger.info("=== Full pipeline complete ===")
    return {
        "bronze_articles": len(articles),
        "silver_processed": len(processed_ids),
        "gold_insights": len(insights),
    }


if __name__ == "__main__":
    asyncio.run(full_pipeline())
