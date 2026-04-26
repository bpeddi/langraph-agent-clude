from agent.router import extract_ticker


def test_extracts_ticker_from_query():
    assert extract_ticker("Analyze NVDA options strategies") == "NVDA"
    assert extract_ticker("What is AAPL doing today?") == "AAPL"
    assert extract_ticker("no ticker here") == "SPY"
    assert extract_ticker("Buy SPY calls") == "SPY"
