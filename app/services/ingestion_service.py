"""Bronze layer — raw news ingestion service using SourceRegistry."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.logging import logger
from app.services.sources.registry import SourceRegistry, create_default_registry

BRONZE_DIR = Path("data/bronze")
BRONZE_DIR.mkdir(parents=True, exist_ok=True)

_registry: SourceRegistry | None = None


def get_registry() -> SourceRegistry:
    """Return the default source registry (lazy init)."""
    global _registry
    if _registry is None:
        _registry = create_default_registry()
    return _registry


async def fetch_news(query: str = "financial markets") -> list[dict[str, Any]]:
    """Fetch financial news from all registered sources.

    Args:
        query: Search query (used for logging).

    Returns:
        List of raw article dicts from all sources.
    """
    registry = get_registry()
    articles = await registry.fetch_all()

    # Persist raw data to bronze layer
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filepath = BRONZE_DIR / f"news_{timestamp}.json"
    filepath.write_text(json.dumps(articles, indent=2, default=str), encoding="utf-8")
    logger.info("Saved %d articles to %s", len(articles), filepath)

    return articles


async def fetch_from_source(source_name: str) -> list[dict[str, Any]]:
    """Fetch from a specific source only.

    Args:
        source_name: Name of the registered source.

    Returns:
        List of raw article dicts.
    """
    registry = get_registry()
    articles = await registry.fetch_one(source_name)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filepath = BRONZE_DIR / f"{source_name}_{timestamp}.json"
    filepath.write_text(json.dumps(articles, indent=2, default=str), encoding="utf-8")
    logger.info("Saved %d articles from %s to %s", len(articles), source_name, filepath)

    return articles
