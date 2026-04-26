# Product Requirements Document — AI Trading Agent

**Version:** 0.1  
**Status:** Active Development  
**Owner:** bpeddi  

---

## 1. Problem Statement

Retail options traders spend significant time manually aggregating information before making a trade decision: reading news, pulling price charts, calculating technical indicators, and evaluating options chains. This process is slow, error-prone, and difficult to do consistently — especially during fast-moving market conditions.

There is no single tool that combines real-time market news, technical analysis, and options strategy generation into one actionable output.

---

## 2. Product Vision

> Give any trader an instant, AI-generated options trading brief for any stock — combining live market data, technical signals, recent news, and concrete strategy recommendations — in under 30 seconds.

---

## 3. Target Users

| User | Description |
|---|---|
| **Active retail options trader** | Trades weekly or monthly, familiar with calls/puts, spreads, and Greeks |
| **Quant-curious developer** | Wants to automate research workflows, comfortable running Python scripts |
| **Portfolio manager** | Needs rapid screening across multiple tickers before market open |

---

## 4. Core Features (v1)

### 4.1 Natural Language Query Interface
- User inputs a plain-English query: *"Analyze NVDA options strategies"*
- Agent automatically extracts the ticker and intent
- No UI required — CLI-first, API-ready

### 4.2 Real-Time Market News
- Fetches top 5 relevant articles via Tavily web search
- Covers: earnings, analyst upgrades/downgrades, macro events, sector moves
- Summarized and scored by relevance

### 4.3 Live Market Data (Alpaca)
- Latest bid/ask quote
- Up to 365 days of daily OHLCV bars
- Options chain for expirations 7–90 days out:
  - Strike, expiry, call/put type
  - Implied volatility (IV)
  - Greeks: delta, gamma, theta

### 4.4 Technical Analysis
- **RSI(14)** — momentum / overbought-oversold
- **MACD(12,26,9)** — trend direction and crossovers
- **Bollinger Bands(20,2)** — volatility and price extremes
- **ATR(14)** — average true range for position sizing
- **Moving Averages** — 20, 50, 200-day
- **Volume analysis** — last vs. 20-day average ratio
- **Momentum score** — composite -1 to +1 signal

### 4.5 AI-Generated Options Strategies
- Claude analyzes technicals + news + options chain
- Outputs 1–3 strategy recommendations, each with:
  - Strategy name (e.g., bull call spread, cash-secured put)
  - Legs: action, type, strike, expiry, quantity
  - Max profit / max loss
  - Breakeven price(s)
  - Ideal market conditions
  - Rationale (2–3 sentences)

### 4.6 Formatted Trading Brief
- Final Markdown report with four sections:
  - **Summary** — one-paragraph overview
  - **Technical Outlook** — indicator highlights
  - **Key News** — top 3 relevant headlines
  - **Options Strategies** — structured recommendations

---

## 5. Architecture

The agent is implemented as a **LangGraph directed graph** with parallel data-gathering nodes:

```
Router → [Web Search ‖ Market Data] → Technicals → Options Strategy → Formatter
```

- All nodes are stateless functions operating on a shared `AgentState` TypedDict
- External API calls use exponential backoff via `tenacity`
- Deployed as a container on **AWS AgentCore** (Amazon Bedrock AgentCore)
- Infrastructure provisioned with **AWS CDK** (Python)
- Secrets managed in **AWS Secrets Manager** — no keys in code or environment at runtime

---

## 6. Non-Goals (v1)

- No order execution — read-only analysis only
- No portfolio tracking or position management
- No persistent user accounts or history
- No real-time streaming / websocket updates
- No backtesting engine
- No multi-leg complex options (butterflies, calendars) in v1

---

## 7. Success Metrics

| Metric | Target |
|---|---|
| End-to-end latency (query → brief) | < 30 seconds |
| Unit test coverage (agent/) | > 80% |
| Integration test pass rate | 100% on live Alpaca API |
| Options strategy output completeness | All 6 required fields present per strategy |
| Deployment reliability | Zero manual steps after `cdk deploy` |

---

## 8. Roadmap

### v0.1 — Local CLI (current)
- [x] LangGraph graph with all 5 nodes
- [x] Alpaca market data + options chain
- [x] Technical indicator computation (RSI, MACD, BB, ATR, MAs)
- [x] Claude-powered strategy generation and formatting
- [x] Unit and integration test suite
- [x] AWS CDK infra skeleton

### v0.2 — AWS Deployment
- [ ] CI/CD via GitHub Actions (lint + test + CDK deploy)
- [ ] Store secrets in Secrets Manager post-deploy
- [ ] AgentCore invocation contract integration
- [ ] CloudWatch dashboards for latency and errors

### v0.3 — Quality & Coverage
- [ ] IV rank / IV percentile calculation from historical IV
- [ ] Multi-timeframe technical analysis (daily + hourly)
- [ ] Strategy backtesting against historical options data
- [ ] Ticker screening mode (scan a watchlist, not just one stock)

### v0.4 — Interface
- [ ] REST API endpoint (FastAPI wrapper around `agent.graph.run`)
- [ ] Slack bot integration (slash command → trading brief)
- [ ] Web UI (minimal — query box + rendered Markdown output)

---

## 9. Constraints & Risks

| Risk | Mitigation |
|---|---|
| Alpaca options data requires funded account | Use paper trading keys for development |
| Claude API latency adds ~5–10s per LLM call | Two LLM calls in series; optimize with streaming in v0.3 |
| Tavily search results may be stale or irrelevant | Score filtering + max 5 results; fallback to empty news gracefully |
| Options strategies are AI-generated, not financial advice | Prominent disclaimer in all outputs |
| AWS AgentCore API is new and evolving | Pin CDK and AgentCore SDK versions; monitor changelogs |

---

## 10. Disclaimer

This product is for **educational and research purposes only**. Output does not constitute financial or investment advice. Users are solely responsible for their trading decisions.
