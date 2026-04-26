import pytest
from agent.nodes.technicals import technicals_node


def _make_bars(n=220):
    """Generate synthetic daily OHLCV bars."""
    import random
    from datetime import date, timedelta
    price = 150.0
    bars = []
    start = date(2023, 1, 1)
    for i in range(n):
        change = random.uniform(-3, 3)
        o = round(price, 2)
        c = round(price + change, 2)
        h = round(max(o, c) + random.uniform(0, 2), 2)
        l = round(min(o, c) - random.uniform(0, 2), 2)
        v = random.randint(1_000_000, 10_000_000)
        bars.append({"t": str(start + timedelta(days=i)), "o": o, "h": h, "l": l, "c": c, "v": v})
        price = c
    return bars


def test_technicals_returns_expected_keys():
    state = {
        "ticker": "TEST",
        "query": "test",
        "market_data": {"bars": _make_bars()},
        "market_news": [],
        "technical_analysis": {},
        "options_strategy": {},
        "messages": [],
        "final_answer": "",
    }
    result = technicals_node(state)
    ta = result["technical_analysis"]

    assert ta["ticker"] == "TEST"
    assert "rsi_14" in ta
    assert "macd" in ta
    assert "bollinger_bands" in ta
    assert "atr_14" in ta
    assert "moving_averages" in ta
    assert "volume" in ta
    assert -1.0 <= ta["momentum_score"] <= 1.0


def test_technicals_empty_bars():
    state = {
        "ticker": "EMPTY",
        "query": "test",
        "market_data": {"bars": []},
        "market_news": [],
        "technical_analysis": {},
        "options_strategy": {},
        "messages": [],
        "final_answer": "",
    }
    result = technicals_node(state)
    assert "error" in result["technical_analysis"]


def test_rsi_range():
    state = {
        "ticker": "RSI",
        "query": "test",
        "market_data": {"bars": _make_bars(100)},
        "market_news": [],
        "technical_analysis": {},
        "options_strategy": {},
        "messages": [],
        "final_answer": "",
    }
    result = technicals_node(state)
    rsi = result["technical_analysis"]["rsi_14"]
    assert 0 <= rsi <= 100
