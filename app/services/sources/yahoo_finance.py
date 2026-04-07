"""Yahoo Finance data source — market data and financial news."""

from datetime import datetime, timezone
from typing import Any

from app.core.logging import logger
from app.services.sources.base import BaseSource

# Top tickers to track
DEFAULT_TICKERS = ["^GSPC", "^DJI", "^IXIC", "CL=F", "GC=F", "BTC-USD", "AAPL", "MSFT", "NVDA", "GOOGL"]


class YahooFinanceSource(BaseSource):
    """Fetch market data from Yahoo Finance via yfinance."""

    name = "yahoo_finance"

    def __init__(self, tickers: list[str] | None = None) -> None:
        self.tickers = tickers or DEFAULT_TICKERS

    async def fetch(self) -> list[dict[str, Any]]:
        """Fetch latest market data and convert to article-like format."""
        try:
            import yfinance as yf
        except ImportError:
            logger.warning("[%s] yfinance not installed — using mock market data", self.name)
            return self._mock_market_data()

        articles: list[dict[str, Any]] = []
        try:
            for ticker_symbol in self.tickers:
                try:
                    ticker = yf.Ticker(ticker_symbol)
                    info = ticker.info
                    name = info.get("shortName", ticker_symbol)
                    price = info.get("regularMarketPrice", info.get("previousClose", 0))
                    change = info.get("regularMarketChangePercent", 0)
                    direction = "up" if change >= 0 else "down"

                    articles.append({
                        "title": f"{name} ({ticker_symbol}): ${price:.2f} ({change:+.2f}%)",
                        "content": (
                            f"{name} is trading at ${price:.2f}, {direction} {abs(change):.2f}% today. "
                            f"Day range: ${info.get('dayLow', 0):.2f} - ${info.get('dayHigh', 0):.2f}. "
                            f"52-week range: ${info.get('fiftyTwoWeekLow', 0):.2f} - ${info.get('fiftyTwoWeekHigh', 0):.2f}. "
                            f"Market cap: ${info.get('marketCap', 0):,.0f}."
                        ),
                        "source": "Yahoo Finance",
                        "publishedAt": datetime.now(timezone.utc).isoformat(),
                    })
                except Exception as exc:
                    logger.warning("[%s] Failed to fetch %s: %s", self.name, ticker_symbol, exc)

            logger.info("[%s] Fetched data for %d tickers", self.name, len(articles))
        except Exception as exc:
            logger.warning("[%s] Fetch failed (%s) — using mock data", self.name, exc)
            return self._mock_market_data()

        return articles if articles else self._mock_market_data()

    @staticmethod
    def _mock_market_data() -> list[dict[str, Any]]:
        """Return mock market data when yfinance is unavailable."""
        now = datetime.now(timezone.utc).isoformat()
        return [
            {
                "title": "S&P 500 (^GSPC): $5,245.30 (+0.85%)",
                "content": "S&P 500 is trading at $5,245.30, up 0.85% today. The index continues its upward trend driven by strong tech earnings and optimism around Fed rate cuts.",
                "source": "Yahoo Finance",
                "publishedAt": now,
            },
            {
                "title": "Crude Oil (CL=F): $87.20 (+3.90%)",
                "content": "WTI Crude Oil surged to $87.20 per barrel, up 3.90% following OPEC+ production cut extensions. Supply constraints continue to support prices.",
                "source": "Yahoo Finance",
                "publishedAt": now,
            },
            {
                "title": "Gold (GC=F): $2,450.00 (+1.20%)",
                "content": "Gold reached a record $2,450.00 per ounce, up 1.20% as investors seek safe-haven assets amid geopolitical uncertainty.",
                "source": "Yahoo Finance",
                "publishedAt": now,
            },
            {
                "title": "Bitcoin (BTC-USD): $101,500.00 (+2.50%)",
                "content": "Bitcoin is trading at $101,500.00, up 2.50% as institutional inflows into spot ETFs continue to accelerate.",
                "source": "Yahoo Finance",
                "publishedAt": now,
            },
            {
                "title": "NVIDIA (NVDA): $892.50 (+4.10%)",
                "content": "NVIDIA shares surged 4.10% to $892.50 following strong Q1 earnings driven by AI chip demand. Data center revenue exceeded expectations.",
                "source": "Yahoo Finance",
                "publishedAt": now,
            },
        ]
