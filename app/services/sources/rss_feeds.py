"""RSS feed data source — Reuters, CNBC, etc."""

from datetime import datetime, timezone
from typing import Any
from xml.etree import ElementTree

import httpx

from app.core.logging import logger
from app.services.sources.base import BaseSource

DEFAULT_FEEDS = [
    ("https://feeds.reuters.com/reuters/businessNews", "Reuters"),
    ("https://www.cnbc.com/id/100003114/device/rss/rss.html", "CNBC"),
    ("https://feeds.bloomberg.com/markets/news.rss", "Bloomberg"),
]


class RSSFeedSource(BaseSource):
    """Fetch financial news from RSS feeds."""

    name = "rss_feeds"

    def __init__(self, feeds: list[tuple[str, str]] | None = None) -> None:
        self.feeds = feeds or DEFAULT_FEEDS

    async def fetch(self) -> list[dict[str, Any]]:
        articles: list[dict[str, Any]] = []

        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            for url, source_name in self.feeds:
                try:
                    resp = await client.get(url)
                    resp.raise_for_status()
                    items = self._parse_rss(resp.text, source_name)
                    articles.extend(items)
                    logger.info("[%s] Fetched %d items from %s", self.name, len(items), source_name)
                except Exception as exc:
                    logger.warning("[%s] Failed to fetch %s: %s", self.name, source_name, exc)

        if not articles:
            logger.warning("[%s] No RSS articles fetched — using mock data", self.name)
            return self._mock_rss_data()

        return articles

    @staticmethod
    def _parse_rss(xml_text: str, source_name: str) -> list[dict[str, Any]]:
        """Parse RSS XML into article dicts."""
        articles: list[dict[str, Any]] = []
        try:
            root = ElementTree.fromstring(xml_text)
            for item in root.findall(".//item")[:10]:
                title = item.findtext("title", "").strip()
                description = item.findtext("description", "").strip()
                pub_date = item.findtext("pubDate", "")

                if title:
                    articles.append({
                        "title": title,
                        "content": description or title,
                        "source": source_name,
                        "publishedAt": pub_date or datetime.now(timezone.utc).isoformat(),
                    })
        except ElementTree.ParseError as exc:
            logger.warning("RSS parse error for %s: %s", source_name, exc)
        return articles

    @staticmethod
    def _mock_rss_data() -> list[dict[str, Any]]:
        """Return mock RSS data when feeds are unavailable."""
        now = datetime.now(timezone.utc).isoformat()
        return [
            {
                "title": "European Markets Close Higher on ECB Rate Decision",
                "content": "European stock markets closed higher after the ECB held rates steady, signaling potential cuts in the coming months. The STOXX 600 gained 0.6%.",
                "source": "Reuters RSS",
                "publishedAt": now,
            },
            {
                "title": "US Housing Market Shows Signs of Recovery",
                "content": "New home sales rose 5.2% in March, beating expectations as mortgage rates stabilized. The housing sector shows early signs of recovery.",
                "source": "CNBC RSS",
                "publishedAt": now,
            },
            {
                "title": "China Manufacturing PMI Expands for Third Consecutive Month",
                "content": "China's manufacturing PMI came in at 51.2, marking the third consecutive month of expansion. Export orders showed particular strength.",
                "source": "Bloomberg RSS",
                "publishedAt": now,
            },
        ]
