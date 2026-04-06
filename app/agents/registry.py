"""Agent registry for routing queries to specialized agents."""

from typing import Optional

from app.agents.base_agent import BaseAgent
from app.agents.commodities_agent import CommoditiesAgent
from app.agents.equities_agent import EquitiesAgent
from app.agents.macro_agent import MacroEconomyAgent

_AGENTS: dict[str, BaseAgent] = {
    "macro": MacroEconomyAgent(),
    "commodities": CommoditiesAgent(),
    "equities": EquitiesAgent(),
}

# Default agent when none specified
_DEFAULT_AGENT = MacroEconomyAgent()
_DEFAULT_AGENT.name = "general"
_DEFAULT_AGENT.category_filter = None


def get_agent(name: Optional[str] = None) -> BaseAgent:
    """Return the requested agent or the default general agent."""
    if name and name in _AGENTS:
        return _AGENTS[name]
    return _DEFAULT_AGENT


def list_agents() -> list[str]:
    """Return available agent names."""
    return list(_AGENTS.keys())
