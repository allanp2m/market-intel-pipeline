"""Gold layer — market insight generation."""

import json
from datetime import date, datetime, timezone

from openai import AsyncOpenAI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import logger
from app.models.insight import Insight
from app.models.news import News

settings = get_settings()
openai_client = AsyncOpenAI(api_key=settings.openai_api_key)


async def generate_market_insights(db: AsyncSession) -> list[Insight]:
    """Generate daily insights from recent silver-layer news.

    Returns:
        List of persisted Insight records.
    """
    # Fetch recent articles
    result = await db.execute(
        select(News).order_by(News.created_at.desc()).limit(50)
    )
    articles = result.scalars().all()

    if not articles:
        logger.warning("No articles found for insight generation")
        return []

    summaries = "\n\n".join(
        f"[{a.category or 'unknown'}] {a.title}: {a.summary or a.content[:300]}"
        for a in articles
    )

    insights = []
    for insight_type in ("daily_summary", "trend_analysis", "topic_clusters"):
        content = await _generate_insight(insight_type, summaries)
        record = Insight(
            insight_date=date.today(),
            insight_type=insight_type,
            title=f"{insight_type.replace('_', ' ').title()} — {date.today()}",
            content=content,
            topics={"categories": list({a.category for a in articles if a.category})},
        )
        db.add(record)
        insights.append(record)

    await db.flush()
    logger.info("Generated %d insights for %s", len(insights), date.today())
    return insights


async def _generate_insight(insight_type: str, summaries: str) -> str:
    """Call LLM to generate a specific type of insight."""
    prompts = {
        "daily_summary": (
            "You are a senior financial analyst. Based on the following news summaries, "
            "write a concise daily market briefing covering the most important developments."
        ),
        "trend_analysis": (
            "You are a senior financial analyst. Identify and describe the top 3-5 market trends "
            "emerging from the following news summaries. For each trend, explain its potential impact."
        ),
        "topic_clusters": (
            "You are a senior financial analyst. Group the following news into thematic clusters. "
            "For each cluster, provide a label and a brief synthesis of the key narratives."
        ),
    }

    try:
        resp = await openai_client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": prompts.get(insight_type, prompts["daily_summary"])},
                {"role": "user", "content": summaries[:6000]},
            ],
            temperature=0.4,
            max_tokens=1024,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("Insight generation failed for %s: %s", insight_type, exc)
        return f"Insight generation failed: {exc}"
