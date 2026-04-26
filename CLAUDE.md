# CLAUDE.md

This file provides guidance to Claude when working with code in this repository.

## Project Overview

This is an **AI Trading Agent** built with the LangGraph framework, deployed on AWS AgentCore (Amazon Bedrock AgentCore). The agent:
- Searches the web for real-time market news
- Retrieves market data and options chains from the Alpaca Markets API
- Analyzes stock momentum and technical indicators
- Generates options strategies and trade ideas

> **Note:** This project is under active development — not all files and components described here exist yet.

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Framework | LangGraph (Python) |
| Deployment Platform | AWS AgentCore (Amazon Bedrock AgentCore) |
| Infrastructure as Code | AWS CDK (Python) |
| Market Data | Alpaca Markets API |
| CI/CD | GitHub Actions |
| Language | Python 3.11+ |

---

## Environment Variables & API Keys

All secrets are stored in **AWS Secrets Manager** and injected at runtime. Never hardcode keys.

| Variable | Description | Source |
|---|---|---|
| `ALPACA_API_KEY` | Alpaca Markets API key | AWS Secrets Manager |
| `ALPACA_SECRET_KEY` | Alpaca Markets secret key | AWS Secrets Manager |
| `ALPACA_BASE_URL` | `https://data.alpaca.markets` | AWS Secrets Manager or env |
| `SEARCH_API_KEY` | Web search API key (e.g., Tavily or Serper) | AWS Secrets Manager |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | LLM provider key | AWS Secrets Manager |

For local development, create a `.env` file (never commit it — it's in `.gitignore`):
```bash
ALPACA_API_KEY=your_key_here
ALPACA_SECRET_KEY=your_secret_here
ALPACA_BASE_URL=https://data.alpaca.markets
SEARCH_API_KEY=your_search_key
```

---

## Build & Run Commands

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Run the agent locally (interactive)
python -m agent.graph

# Run with a specific stock query
python -m agent.graph --query "Analyze NVDA options strategies"
```

### CDK Infrastructure

```bash
# Install CDK dependencies
cd infra && pip install -r requirements.txt

# Synthesize CloudFormation template
cdk synth

# Deploy to AWS (requires AWS credentials)
cdk deploy --all

# Destroy infrastructure
cdk destroy --all
```

---

## Test Commands

```bash
# Run all tests
pytest

# Run unit tests only
pytest tests/unit/

# Run integration tests (requires live API keys)
pytest tests/integration/ -m integration

# Run a single test file
pytest tests/unit/test_technicals.py -v

# Run with coverage report
pytest --cov=agent --cov-report=html
```

---

## Lint & Format Commands

```bash
# Format code
black agent/ infra/ tests/

# Lint
ruff check agent/ infra/ tests/

# Type check
mypy agent/

# Run all checks (same as CI)
black --check . && ruff check . && mypy agent/
```

---

## CI/CD — GitHub Actions

### `ci.yml` — Runs on every Pull Request
1. Checkout code
2. Set up Python 3.11
3. Install dependencies
4. Run `black --check` + `ruff check` + `mypy`
5. Run unit tests with `pytest tests/unit/`
6. CDK synth (validates infrastructure compiles)

### `deploy.yml` — Runs on merge to `main`
1. Checkout code
2. Configure AWS credentials (via GitHub OIDC role — preferred over static keys)
3. Run full test suite
4. `cdk deploy --all --require-approval never`
5. Post deployment summary as a workflow annotation

**Required GitHub Secrets:**
- `AWS_ROLE_ARN` — IAM role ARN for GitHub OIDC
- `AWS_REGION` — e.g., `us-east-1`

---

## Agent Architecture (LangGraph)

The agent is a **ReAct-style graph** with the following nodes:

```
[User Query]
     │
     ▼
[Router Node]
  ├── market_news_needed?  ──▶  [Web Search Node]       ──▶  [Synthesize]
  ├── stock_data_needed?   ──▶  [Alpaca Data Node]  ──▶  [Technicals Node]
  └── options_needed?      ──▶  [Options Strategy Node]
                                        │
                                        ▼
                               [Response Formatter]
                                        │
                                        ▼
                                 [Final Answer]
```

### Key Nodes

**`web_search.py`** — Searches the web for market news, earnings announcements, macro events, and sentiment for a given ticker or topic.

**`market_data.py`** — Calls the Alpaca Markets API to fetch:
- Latest quote and trade data
- Historical OHLCV bars (daily, hourly, 15-min)
- Options chain data (strikes, expiries, IV, Greeks)

**`technicals.py`** — Computes technical indicators including:
- RSI, MACD, Bollinger Bands, ATR
- 20/50/200-day moving averages
- Volume analysis and momentum score

**`options_strategy.py`** — Generates options strategy recommendations based on:
- Directional bias (bullish / bearish / neutral)
- IV rank / IV percentile
- DTE preferences and risk/reward targets
- Examples: covered calls, cash-secured puts, debit spreads, iron condors

---

## AWS AgentCore Deployment Notes

- The agent is packaged as a **container image** and deployed to AgentCore.
- The CDK stack in `infra/stacks/agent_stack.py` provisions:
  - AgentCore agent resource
  - IAM execution role with least-privilege permissions
  - Secrets Manager access policy
  - CloudWatch log group for observability
- AgentCore handles scaling, invocation routing, and tracing.
- The agent entrypoint must conform to the AgentCore invocation contract.

---

## Key Conventions

- All external API calls must use **exponential backoff** with retries (use `tenacity`).
- LangGraph state must be **serializable** — no live objects or open connections in state.
- Options strategy output must always include: strategy name, legs, max profit, max loss, breakeven(s), and ideal market conditions.
- Technical analysis must cite the timeframe and period used (e.g., "RSI(14) on daily bars").
- Log every external API call at `DEBUG` level; never log raw API keys or secret values.
- Use `python-dotenv` for local `.env` loading; never rely on it in production (use Secrets Manager).
