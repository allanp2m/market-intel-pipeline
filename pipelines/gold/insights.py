"""Gold flow — insight generation."""

import asyncio
import json
from datetime import date
from pathlib import Path

from prefect import flow, task

from app.core.database import async_session_factory
from app.core.logging import logger
from app.services.insight_service import generate_market_insights


@task(name="generate_insights", retries=1)
async def generate_insights_task() -> list[dict]:
    """Generate market insights from silver-layer data."""
    async with async_session_factory() as db:
        insights = await generate_market_insights(db)
        await db.commit()
        return [
            {"id": i.id, "type": i.insight_type, "title": i.title}
            for i in insights
        ]


@flow(name="gold_flow", log_prints=True)
async def gold_flow() -> list[dict]:
    """Gold pipeline: generate daily market insights."""
    logger.info("Starting gold insight generation flow")
    results = await generate_insights_task()

    # Persist to gold data dir
    gold_dir = Path("data/gold")
    gold_dir.mkdir(parents=True, exist_ok=True)
    (gold_dir / f"insights_{date.today()}.json").write_text(
        json.dumps(results, indent=2, default=str), encoding="utf-8"
    )

    logger.info("Gold flow complete — %d insights generated", len(results))
    return results


if __name__ == "__main__":
    asyncio.run(gold_flow())
