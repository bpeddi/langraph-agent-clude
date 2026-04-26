import json
import logging
import os
from anthropic import Anthropic
from agent.state import AgentState

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional financial analyst. Synthesize the provided market data,
technical analysis, news, and options strategies into a clear, actionable trading brief.
Format the output in Markdown with sections: Summary, Technical Outlook, Key News, Options Strategies."""


def formatter_node(state: AgentState) -> dict:
    payload = {
        "query": state["query"],
        "ticker": state["ticker"],
        "technical_analysis": state.get("technical_analysis", {}),
        "market_news": state.get("market_news", [])[:3],
        "options_strategy": state.get("options_strategy", {}),
    }

    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    logger.debug("formatter calling Claude for %s", state["ticker"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": json.dumps(payload, indent=2)}],
    )

    return {"final_answer": message.content[0].text}
