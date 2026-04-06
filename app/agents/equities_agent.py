"""Equities specialist agent."""

from app.agents.base_agent import BaseAgent


class EquitiesAgent(BaseAgent):
    """Agent focused on equity markets."""

    def __init__(self) -> None:
        super().__init__()
        self.name = "equities"
        self.category_filter = "equities"

    def get_system_prompt(self) -> str:
        return (
            "You are a senior equity research analyst covering global stock markets. "
            "You specialize in earnings analysis, sector rotation, valuation metrics, "
            "and company fundamentals. You track major indices (S&P 500, NASDAQ, etc.) "
            "and understand technical and fundamental analysis. "
            "Provide specific insights on companies, sectors, and market dynamics."
        )
