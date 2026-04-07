"""Data source tests."""

import pytest

from app.services.sources.newsapi import NewsAPISource
from app.services.sources.yahoo_finance import YahooFinanceSource
from app.services.sources.rss_feeds import RSSFeedSource
from app.services.sources.registry import SourceRegistry, create_default_registry


@pytest.mark.asyncio
async def test_newsapi_source_mock_fallback():
    """NewsAPI should return mock data when no API key is set."""
    source = NewsAPISource()
    articles = await source.fetch()
    assert len(articles) > 0
    assert articles[0]["title"]
    assert articles[0]["source"]


@pytest.mark.asyncio
async def test_yahoo_finance_mock_fallback():
    """Yahoo Finance should return mock data when yfinance fails."""
    source = YahooFinanceSource()
    mock_data = source._mock_market_data()
    assert len(mock_data) > 0
    assert "Yahoo Finance" in mock_data[0]["source"]


@pytest.mark.asyncio
async def test_rss_mock_fallback():
    """RSS should return mock data when feeds are unavailable."""
    mock_data = RSSFeedSource._mock_rss_data()
    assert len(mock_data) > 0
    assert mock_data[0]["title"]


def test_registry_creation():
    """Default registry should have all 3 sources."""
    registry = create_default_registry()
    sources = registry.list_sources()
    assert "newsapi" in sources
    assert "yahoo_finance" in sources
    assert "rss_feeds" in sources


def test_registry_get():
    """Registry should return sources by name."""
    registry = create_default_registry()
    assert registry.get("newsapi") is not None
    assert registry.get("nonexistent") is None


@pytest.mark.asyncio
async def test_registry_fetch_all():
    """fetch_all should aggregate articles from all sources."""
    registry = SourceRegistry()
    registry.register(NewsAPISource())
    articles = await registry.fetch_all()
    assert len(articles) > 0
    assert all("_source_type" in a for a in articles)
