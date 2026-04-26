import re
from agent.state import AgentState


def extract_ticker(query: str) -> str:
    """Pull the first all-caps word (1-5 letters) from the query as the ticker."""
    match = re.search(r"\b([A-Z]{1,5})\b", query)
    return match.group(1) if match else "SPY"


def router_node(state: AgentState) -> dict:
    ticker = extract_ticker(state["query"])
    return {"ticker": ticker, "messages": [], "market_news": [], "market_data": {}, "technical_analysis": {}, "options_strategy": {}}
