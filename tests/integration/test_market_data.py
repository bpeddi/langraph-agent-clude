import pytest
from agent.nodes.market_data import market_data_node


@pytest.mark.integration
def test_market_data_live_quote():
    state = {
        "ticker": "AAPL",
        "query": "test",
        "market_data": {},
        "market_news": [],
        "technical_analysis": {},
        "options_strategy": {},
        "messages": [],
        "final_answer": "",
    }
    result = market_data_node(state)
    md = result["market_data"]

    assert md["ticker"] == "AAPL"
    assert "quote" in md
    assert md["quote"]["ask"] > 0
    assert len(md["bars"]) > 50
