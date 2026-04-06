"""Bronze layer — raw news ingestion service."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import logger

BRONZE_DIR = Path("data/bronze")
BRONZE_DIR.mkdir(parents=True, exist_ok=True)

# Fallback mock data when NEWS_API_KEY is not configured
MOCK_ARTICLES: list[dict[str, Any]] = [
    {
        "title": "Federal Reserve Signals Potential Rate Cuts Amid Cooling Inflation",
        "content": "The Federal Reserve indicated it may begin cutting interest rates in the coming months as inflation data shows signs of cooling. Markets reacted positively with the S&P 500 gaining 1.2%.",
        "source": "Reuters",
        "publishedAt": "2026-04-06T08:00:00Z",
    },
    {
        "title": "Oil Prices Surge on OPEC+ Production Cut Extension",
        "content": "Crude oil prices jumped 4% after OPEC+ members agreed to extend production cuts through Q3. Brent crude rose to $87 per barrel.",
        "source": "Bloomberg",
        "publishedAt": "2026-04-06T09:30:00Z",
    },
    {
        "title": "Tech Giants Report Strong Q1 Earnings, AI Spending Soars",
        "content": "Major technology companies reported better-than-expected Q1 earnings driven by massive AI infrastructure investments. NVIDIA, Microsoft, and Google all beat analyst estimates.",
        "source": "CNBC",
        "publishedAt": "2026-04-05T14:00:00Z",
    },
    {
        "title": "Gold Hits Record High as Geopolitical Tensions Escalate",
        "content": "Gold prices reached an all-time high of $2,450 per ounce as investors sought safe-haven assets amid escalating geopolitical tensions in the Middle East.",
        "source": "Financial Times",
        "publishedAt": "2026-04-05T11:00:00Z",
    },
    {
        "title": "Bitcoin Surpasses $100K Following Spot ETF Inflows",
        "content": "Bitcoin crossed the $100,000 mark for the first time, fueled by record inflows into spot Bitcoin ETFs. Institutional adoption continues to accelerate.",
        "source": "CoinDesk",
        "publishedAt": "2026-04-04T16:00:00Z",
    },
]


async def fetch_news(query: str = "financial markets") -> list[dict[str, Any]]:
    """Fetch financial news from NewsAPI or return mock data.

    Args:
        query: Search query for news articles.

    Returns:
        List of raw article dicts.
    """
    settings = get_settings()

    if not settings.news_api_key:
        logger.info("No NEWS_API_KEY configured — using mock data")
        articles = MOCK_ARTICLES
    else:
        try:
            articles = await _fetch_from_api(query, settings)
        except Exception as exc:
            logger.warning("NewsAPI call failed (%s) — falling back to mock data", exc)
            articles = MOCK_ARTICLES

    # Persist raw data to bronze layer
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filepath = BRONZE_DIR / f"news_{timestamp}.json"
    filepath.write_text(json.dumps(articles, indent=2, default=str), encoding="utf-8")
    logger.info("Saved %d articles to %s", len(articles), filepath)

    return articles


async def _fetch_from_api(query: str, settings: Any) -> list[dict[str, Any]]:
    """Call NewsAPI and return articles."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            settings.news_api_url,
            params={"q": query, "language": "en", "sortBy": "publishedAt", "pageSize": 20},
            headers={"X-Api-Key": settings.news_api_key},
        )
        resp.raise_for_status()
        data = resp.json()
        logger.info("Fetched %d articles from NewsAPI", len(data.get("articles", [])))
        return data.get("articles", [])
