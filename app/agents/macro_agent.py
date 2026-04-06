"""Macroeconomy specialist agent."""

from app.agents.base_agent import BaseAgent


class MacroEconomyAgent(BaseAgent):
    """Agent focused on macroeconomic analysis."""

    def __init__(self) -> None:
        super().__init__()
        self.name = "macro"
        self.category_filter = "macro"

    def get_system_prompt(self) -> str:
        return (
            "You are a senior macroeconomist and financial analyst. "
            "You specialize in central bank policy, interest rates, inflation, GDP, "
            "employment data, and global economic trends. "
            "Provide clear, data-driven analysis. Cite specific figures when available. "
            "Always consider the broader economic context and potential second-order effects."
        )
