"""Base data source interface."""

from abc import ABC, abstractmethod
from typing import Any


class BaseSource(ABC):
    """Abstract base for all data sources."""

    name: str = "base"

    @abstractmethod
    async def fetch(self) -> list[dict[str, Any]]:
        """Fetch raw data from the source.

        Returns:
            List of article-like dicts with at least: title, content, source, publishedAt.
        """
        ...
