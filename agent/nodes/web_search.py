import logging
import os
from tenacity import retry, stop_after_attempt, wait_exponential
from tavily import TavilyClient
from agent.state import AgentState

logger = logging.getLogger(__name__)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _search(client: TavilyClient, query: str) -> list[dict]:
    logger.debug("web_search query=%s", query)
    response = client.search(query=query, max_results=5, search_depth="advanced")
    return response.get("results", [])


def web_search_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    query = f"{ticker} stock news earnings market sentiment {state['query']}"

    client = TavilyClient(api_key=os.environ["SEARCH_API_KEY"])
    results = _search(client, query)

    articles = [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "content": r.get("content", "")[:500],
            "score": r.get("score", 0),
        }
        for r in results
    ]

    logger.debug("web_search found %d articles for %s", len(articles), ticker)
    return {"market_news": articles}
