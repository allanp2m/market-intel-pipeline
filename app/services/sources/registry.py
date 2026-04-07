"""Source registry — manages and orchestrates multiple data sources."""

from typing import Any

from app.core.logging import logger
from app.services.sources.base import BaseSource
from app.services.sources.newsapi import NewsAPISource
from app.services.sources.rss_feeds import RSSFeedSource
from app.services.sources.yahoo_finance import YahooFinanceSource


class SourceRegistry:
    """Central registry for all data sources."""

    def __init__(self) -> None:
        self._sources: dict[str, BaseSource] = {}

    def register(self, source: BaseSource) -> None:
        """Register a data source."""
        self._sources[source.name] = source
        logger.info("Registered source: %s", source.name)

    def get(self, name: str) -> BaseSource | None:
        """Get a source by name."""
        return self._sources.get(name)

    def list_sources(self) -> list[str]:
        """List all registered source names."""
        return list(self._sources.keys())

    async def fetch_all(self) -> list[dict[str, Any]]:
        """Fetch data from all registered sources."""
        all_articles: list[dict[str, Any]] = []
        for name, source in self._sources.items():
            try:
                articles = await source.fetch()
                # Tag each article with its source type
                for article in articles:
                    article["_source_type"] = name
                all_articles.extend(articles)
                logger.info("Source '%s' returned %d articles", name, len(articles))
            except Exception as exc:
                logger.error("Source '%s' failed: %s", name, exc)
        logger.info("Total articles from all sources: %d", len(all_articles))
        return all_articles

    async def fetch_one(self, name: str) -> list[dict[str, Any]]:
        """Fetch data from a single source."""
        source = self._sources.get(name)
        if not source:
            raise ValueError(f"Unknown source: {name}")
        return await source.fetch()


def create_default_registry() -> SourceRegistry:
    """Create a registry with all default sources."""
    registry = SourceRegistry()
    registry.register(NewsAPISource())
    registry.register(YahooFinanceSource())
    registry.register(RSSFeedSource())
    return registry
