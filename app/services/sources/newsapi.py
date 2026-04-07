"""NewsAPI data source."""

from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import logger
from app.services.sources.base import BaseSource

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


class NewsAPISource(BaseSource):
    """Fetch news from NewsAPI with mock fallback."""

    name = "newsapi"

    async def fetch(self) -> list[dict[str, Any]]:
        settings = get_settings()

        if not settings.news_api_key:
            logger.info("[%s] No API key — using mock data", self.name)
            return MOCK_ARTICLES

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(
                    settings.news_api_url,
                    params={"q": "financial markets", "language": "en", "sortBy": "publishedAt", "pageSize": 20},
                    headers={"X-Api-Key": settings.news_api_key},
                )
                resp.raise_for_status()
                data = resp.json()
                articles = data.get("articles", [])
                logger.info("[%s] Fetched %d articles", self.name, len(articles))
                return articles
        except Exception as exc:
            logger.warning("[%s] API failed (%s) — using mock data", self.name, exc)
            return MOCK_ARTICLES
