import logging
import os
from datetime import date, timedelta
from tenacity import retry, stop_after_attempt, wait_exponential
from alpaca.data.historical import StockHistoricalDataClient, OptionHistoricalDataClient
from alpaca.data.requests import (
    StockLatestQuoteRequest,
    StockBarsRequest,
    OptionChainRequest,
)
from alpaca.data.timeframe import TimeFrame
from agent.state import AgentState

logger = logging.getLogger(__name__)


def _make_clients() -> tuple[StockHistoricalDataClient, OptionHistoricalDataClient]:
    api_key = os.environ["ALPACA_API_KEY"]
    secret_key = os.environ["ALPACA_SECRET_KEY"]
    return (
        StockHistoricalDataClient(api_key, secret_key),
        OptionHistoricalDataClient(api_key, secret_key),
    )


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _get_quote(client: StockHistoricalDataClient, ticker: str) -> dict:
    logger.debug("market_data quote ticker=%s", ticker)
    req = StockLatestQuoteRequest(symbol_or_symbols=ticker)
    quote = client.get_stock_latest_quote(req)[ticker]
    return {
        "ask": float(quote.ask_price),
        "bid": float(quote.bid_price),
        "ask_size": int(quote.ask_size),
        "bid_size": int(quote.bid_size),
    }


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _get_bars(client: StockHistoricalDataClient, ticker: str) -> list[dict]:
    logger.debug("market_data bars ticker=%s", ticker)
    start = date.today() - timedelta(days=365)
    req = StockBarsRequest(
        symbol_or_symbols=ticker,
        timeframe=TimeFrame.Day,
        start=start,
    )
    bars = client.get_stock_bars(req)[ticker]
    return [
        {
            "t": str(b.timestamp),
            "o": float(b.open),
            "h": float(b.high),
            "l": float(b.low),
            "c": float(b.close),
            "v": int(b.volume),
        }
        for b in bars
    ]


def _parse_option_symbol(symbol: str) -> dict:
    """Parse strike, expiry, and type from OCC option symbol (e.g. AAPL240119C00150000)."""
    import re
    m = re.match(r"^[A-Z]+(\d{6})([CP])(\d{8})$", symbol)
    if not m:
        return {"expiry": None, "strike": None, "type": None}
    expiry_str, cp, strike_raw = m.group(1), m.group(2), m.group(3)
    expiry = f"20{expiry_str[:2]}-{expiry_str[2:4]}-{expiry_str[4:]}"
    strike = int(strike_raw) / 1000.0
    return {"expiry": expiry, "strike": strike, "type": "call" if cp == "C" else "put"}


def _get_options_chain(client: OptionHistoricalDataClient, ticker: str) -> list[dict]:
    logger.debug("market_data options_chain ticker=%s", ticker)
    expiry_start = date.today() + timedelta(days=7)
    expiry_end = date.today() + timedelta(days=90)
    req = OptionChainRequest(
        underlying_symbol=ticker,
        expiration_date_gte=expiry_start,
        expiration_date_lte=expiry_end,
    )
    chain = client.get_option_chain(req)
    contracts = []
    for symbol, snap in list(chain.items())[:50]:
        parsed = _parse_option_symbol(symbol)
        greeks = snap.greeks
        quote = snap.latest_quote
        # IV lives directly on the snapshot in alpaca-py, not inside greeks
        iv = getattr(snap, "implied_volatility", None)
        contracts.append(
            {
                "symbol": symbol,
                "expiry": parsed["expiry"],
                "strike": parsed["strike"],
                "type": parsed["type"],
                "iv": float(iv) if iv is not None else None,
                "delta": float(greeks.delta) if greeks and greeks.delta is not None else None,
                "gamma": float(greeks.gamma) if greeks and greeks.gamma is not None else None,
                "theta": float(greeks.theta) if greeks and greeks.theta is not None else None,
                "bid": float(quote.bid_price) if quote and quote.bid_price is not None else None,
                "ask": float(quote.ask_price) if quote and quote.ask_price is not None else None,
            }
        )
    return contracts


def market_data_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    stock_client, options_client = _make_clients()

    quote = _get_quote(stock_client, ticker)
    bars = _get_bars(stock_client, ticker)
    options_chain = _get_options_chain(options_client, ticker)

    return {
        "market_data": {
            "ticker": ticker,
            "quote": quote,
            "bars": bars,
            "options_chain": options_chain,
        }
    }
