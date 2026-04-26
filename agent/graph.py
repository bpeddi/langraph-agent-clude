"""
AI Trading Agent — LangGraph graph definition and CLI entry point.

Usage:
    python -m agent.graph --query "Analyze NVDA options strategies"
"""
import argparse
import logging
import os

from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

from agent.state import AgentState
from agent.router import router_node
from agent.nodes.web_search import web_search_node
from agent.nodes.market_data import market_data_node
from agent.nodes.technicals import technicals_node
from agent.nodes.options_strategy import options_strategy_node
from agent.nodes.formatter import formatter_node

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))


def build_graph() -> StateGraph:
    g = StateGraph(AgentState)

    g.add_node("router", router_node)
    g.add_node("web_search", web_search_node)
    g.add_node("market_data", market_data_node)
    g.add_node("technicals", technicals_node)
    g.add_node("options_strategy", options_strategy_node)
    g.add_node("formatter", formatter_node)

    g.set_entry_point("router")

    # router fans out to parallel data-gathering nodes
    g.add_edge("router", "web_search")
    g.add_edge("router", "market_data")

    # technicals run after market_data (needs bars)
    g.add_edge("market_data", "technicals")

    # options strategy waits for technicals + news
    g.add_edge("technicals", "options_strategy")
    g.add_edge("web_search", "options_strategy")

    # final formatter
    g.add_edge("options_strategy", "formatter")
    g.add_edge("formatter", END)

    return g.compile()


app = build_graph()


def run(query: str) -> str:
    result = app.invoke({"query": query})
    return result["final_answer"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Trading Agent")
    parser.add_argument("--query", default="Analyze SPY options strategies", help="Trading query")
    args = parser.parse_args()

    answer = run(args.query)
    print(answer)
