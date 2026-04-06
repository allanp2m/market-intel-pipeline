"""Agent registry tests."""

from app.agents.registry import get_agent, list_agents


def test_list_agents():
    agents = list_agents()
    assert "macro" in agents
    assert "commodities" in agents
    assert "equities" in agents


def test_get_known_agent():
    agent = get_agent("macro")
    assert agent.name == "macro"
    assert agent.category_filter == "macro"


def test_get_default_agent():
    agent = get_agent(None)
    assert agent.name == "general"
    assert agent.category_filter is None


def test_get_unknown_agent_returns_default():
    agent = get_agent("nonexistent")
    assert agent.name == "general"
