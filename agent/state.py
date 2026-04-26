from typing import Annotated, Any
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class AgentState(TypedDict):
    query: str
    ticker: str
    messages: Annotated[list, add_messages]
    market_news: list[dict]
    market_data: dict[str, Any]
    technical_analysis: dict[str, Any]
    options_strategy: dict[str, Any]
    final_answer: str
