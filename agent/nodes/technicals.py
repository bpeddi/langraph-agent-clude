import logging
import pandas as pd
import ta
from agent.state import AgentState

logger = logging.getLogger(__name__)


def technicals_node(state: AgentState) -> dict:
    bars = state["market_data"].get("bars", [])
    if not bars:
        return {"technical_analysis": {"error": "no bar data available"}}

    df = pd.DataFrame(bars)
    df["t"] = pd.to_datetime(df["t"])
    df = df.sort_values("t").reset_index(drop=True)

    close = df["c"]
    high = df["h"]
    low = df["l"]
    volume = df["v"]

    # RSI(14) on daily bars
    rsi = ta.momentum.RSIIndicator(close=close, window=14)
    rsi_val = round(float(rsi.rsi().iloc[-1]), 2)

    # MACD(12,26,9) on daily bars
    macd_ind = ta.trend.MACD(close=close, window_fast=12, window_slow=26, window_sign=9)
    macd_val = round(float(macd_ind.macd().iloc[-1]), 4)
    macd_signal = round(float(macd_ind.macd_signal().iloc[-1]), 4)
    macd_hist = round(float(macd_ind.macd_diff().iloc[-1]), 4)

    # Bollinger Bands(20,2) on daily bars
    bb = ta.volatility.BollingerBands(close=close, window=20, window_dev=2)
    bb_upper = round(float(bb.bollinger_hband().iloc[-1]), 2)
    bb_lower = round(float(bb.bollinger_lband().iloc[-1]), 2)
    bb_mid = round(float(bb.bollinger_mavg().iloc[-1]), 2)

    # ATR(14) on daily bars
    atr = ta.volatility.AverageTrueRange(high=high, low=low, close=close, window=14)
    atr_val = round(float(atr.average_true_range().iloc[-1]), 4)

    # Moving averages on daily bars
    ma20 = round(float(close.rolling(20).mean().iloc[-1]), 2)
    ma50 = round(float(close.rolling(50).mean().iloc[-1]), 2)
    ma200 = round(float(close.rolling(200).mean().iloc[-1]), 2) if len(close) >= 200 else None

    # Volume analysis
    avg_vol_20 = int(volume.rolling(20).mean().iloc[-1])
    last_vol = int(volume.iloc[-1])
    vol_ratio = round(last_vol / avg_vol_20, 2) if avg_vol_20 else None

    # Momentum score: simple composite [-1..1]
    price = close.iloc[-1]
    momentum_score = 0.0
    if rsi_val > 50:
        momentum_score += 0.25
    if macd_hist > 0:
        momentum_score += 0.25
    if price > ma50:
        momentum_score += 0.25
    if ma50 > ma200 if ma200 else False:
        momentum_score += 0.25
    if rsi_val < 50:
        momentum_score -= 0.25
    if macd_hist < 0:
        momentum_score -= 0.25
    if price < ma50:
        momentum_score -= 0.25

    logger.debug(
        "technicals ticker=%s rsi=%.2f macd_hist=%.4f momentum=%.2f",
        state["ticker"], rsi_val, macd_hist, momentum_score,
    )

    return {
        "technical_analysis": {
            "ticker": state["ticker"],
            "timeframe": "daily bars",
            "last_close": round(float(price), 2),
            "rsi_14": rsi_val,
            "macd": {"macd": macd_val, "signal": macd_signal, "hist": macd_hist},
            "bollinger_bands": {"upper": bb_upper, "mid": bb_mid, "lower": bb_lower},
            "atr_14": atr_val,
            "moving_averages": {"ma20": ma20, "ma50": ma50, "ma200": ma200},
            "volume": {"last": last_vol, "avg_20": avg_vol_20, "ratio": vol_ratio},
            "momentum_score": round(momentum_score, 2),
        }
    }
