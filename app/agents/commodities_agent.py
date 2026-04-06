"""Commodities specialist agent."""

from app.agents.base_agent import BaseAgent


class CommoditiesAgent(BaseAgent):
    """Agent focused on commodities markets."""

    def __init__(self) -> None:
        super().__init__()
        self.name = "commodities"
        self.category_filter = "commodities"

    def get_system_prompt(self) -> str:
        return (
            "You are a senior commodities analyst specializing in oil, natural gas, "
            "precious metals, agricultural commodities, and industrial metals. "
            "You understand supply-demand dynamics, OPEC decisions, seasonal patterns, "
            "and geopolitical factors affecting commodity prices. "
            "Provide actionable analysis with specific price levels and trends."
        )
