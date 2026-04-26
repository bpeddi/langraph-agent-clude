import os

from dotenv import load_dotenv
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestQuoteRequest

load_dotenv()


def print_env_keys() -> None:
    print("ALPACA_API_KEY=", os.environ.get("ALPACA_API_KEY"))
    print("ALPACA_SECRET_KEY=", os.environ.get("ALPACA_SECRET_KEY"))
    print("ALPACA_BASE_URL=", os.environ.get("ALPACA_BASE_URL"))


def get_aapl_quote() -> dict[str, float]:
    api_key = os.environ["ALPACA_API_KEY"]
    secret_key = os.environ["ALPACA_SECRET_KEY"]
    client = StockHistoricalDataClient(api_key, secret_key)
    request = StockLatestQuoteRequest(symbol_or_symbols="AAPL")
    quote = client.get_stock_latest_quote(request)["AAPL"]

    return {
        "symbol": "AAPL",
        "ask_price": float(quote.ask_price),
        "bid_price": float(quote.bid_price),
        "ask_size": int(quote.ask_size),
        "bid_size": int(quote.bid_size),
    }


def test_get_aapl_quote():
    quote = get_aapl_quote()

    assert quote["symbol"] == "AAPL"
    assert quote["ask_price"] >= 0
    assert quote["bid_price"] >= 0
    assert quote["ask_size"] >= 0
    assert quote["bid_size"] >= 0


if __name__ == "__main__":
    print_env_keys()
    print(get_aapl_quote())
