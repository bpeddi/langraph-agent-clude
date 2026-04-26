import logging
import os
from anthropic import Anthropic
from agent.state import AgentState

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert options trader. Given market data and technical analysis,
recommend 1-3 options strategies. For each strategy always include:
- strategy_name
- legs (each with: action, option_type, strike, expiry, quantity)
- max_profit
- max_loss
- breakeven(s)
- ideal_market_conditions
- rationale (2-3 sentences)

Respond with a JSON list of strategy objects and nothing else."""


def options_strategy_node(state: AgentState) -> dict:
    ta = state["technical_analysis"]
    md = state["market_data"]
    news = state["market_news"]

    news_summary = "\n".join(
        f"- {a['title']}" for a in news[:3]
    ) if news else "No news available."

    options_sample = md.get("options_chain", [])[:10]

    user_content = f"""
Ticker: {md['ticker']}
Query: {state['query']}

--- Technical Analysis ---
Last Close: {ta.get('last_close')}
RSI(14) daily: {ta.get('rsi_14')}
MACD hist daily: {ta.get('macd', {}).get('hist')}
Momentum Score: {ta.get('momentum_score')} (range -1 to 1, positive=bullish)
MA20/50/200: {ta.get('moving_averages')}
ATR(14) daily: {ta.get('atr_14')}
Bollinger Bands: {ta.get('bollinger_bands')}

--- Recent News ---
{news_summary}

--- Options Chain Sample (bid/ask/iv/delta) ---
{options_sample}
"""

    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    logger.debug("options_strategy calling Claude for %s", md["ticker"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )

    import json
    raw = message.content[0].text.strip()
    try:
        strategies = json.loads(raw)
    except json.JSONDecodeError:
        strategies = [{"raw": raw}]

    return {"options_strategy": {"ticker": md["ticker"], "strategies": strategies}}
