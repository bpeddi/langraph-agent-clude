# AI Trading Agent

An AI-powered options trading assistant built with [LangGraph](https://github.com/langchain-ai/langgraph) and deployed on AWS AgentCore (Amazon Bedrock AgentCore). Given a natural-language query like *"Analyze NVDA options strategies"*, the agent fetches live market data, computes technical indicators, searches for relevant news, and produces an actionable options strategy brief.

---

## How It Works

```
[User Query]
     │
     ▼
[Router Node]  ──── extracts ticker, initializes state
     │
     ├──▶ [Web Search Node]    ── Tavily: news, earnings, sentiment
     │
     └──▶ [Market Data Node]   ── Alpaca: quote, OHLCV bars, options chain
               │
               ▼
          [Technicals Node]    ── RSI, MACD, Bollinger Bands, ATR, MAs, momentum score
               │
               ▼
          [Options Strategy Node]  ── Claude: strategy recommendations (legs, P&L, breakevens)
               │
               ▼
          [Formatter Node]     ── Claude: Markdown trading brief
               │
               ▼
          [Final Answer]
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Framework | LangGraph (Python) |
| LLM | Anthropic Claude (claude-sonnet-4-6) |
| Deployment Platform | AWS AgentCore (Amazon Bedrock AgentCore) |
| Infrastructure as Code | AWS CDK (Python) |
| Market Data | Alpaca Markets API |
| Web Search | Tavily |
| Language | Python 3.11+ |

---

## Project Structure

```
.
├── agent/
│   ├── graph.py              # LangGraph graph definition + CLI entry point
│   ├── state.py              # AgentState TypedDict
│   ├── router.py             # Ticker extraction, state initialization
│   └── nodes/
│       ├── web_search.py     # Tavily news search
│       ├── market_data.py    # Alpaca quote + bars + options chain
│       ├── technicals.py     # Technical indicator computation
│       ├── options_strategy.py  # Claude-powered strategy generator
│       └── formatter.py      # Claude-powered Markdown report
├── infra/
│   ├── app.py                # CDK app entry point
│   └── stacks/
│       └── agent_stack.py    # ECR image, IAM role, Secrets Manager, CloudWatch
├── tests/
│   ├── unit/                 # No API keys required
│   └── integration/          # Requires live API keys
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
└── cdk.json
```

---

## Quickstart

### Prerequisites

- Python 3.11+
- Alpaca Markets account (free data API)
- Anthropic API key
- Tavily API key (free tier available)

### 1. Clone and install

```bash
git clone https://github.com/bpeddi/ai-trading-agent.git
cd ai-trading-agent
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
```

### 2. Configure environment

Create a `.env` file in the project root (never commit this):

```bash
ALPACA_API_KEY=your_alpaca_api_key
ALPACA_SECRET_KEY=your_alpaca_secret_key
ALPACA_BASE_URL=https://data.alpaca.markets
SEARCH_API_KEY=your_tavily_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
```

### 3. Run the agent

```bash
# Default query
python -m agent.graph

# Custom query
python -m agent.graph --query "Analyze NVDA options strategies"
python -m agent.graph --query "What are bullish plays on AAPL?"
```

---

## Tests

```bash
# Unit tests (no API keys needed)
python -m pytest tests/unit/ -v

# Integration tests (requires live API keys in .env)
python -m pytest tests/integration/ -m integration -v

# All tests with coverage
python -m pytest --cov=agent --cov-report=html
```

---

## Lint & Format

```bash
black agent/ tests/           # format
ruff check agent/ tests/      # lint
mypy agent/                   # type check
```

---

## AWS Deployment

### Prerequisites

- AWS CLI configured (`aws configure`)
- Node.js (for CDK CLI): `npm install -g aws-cdk`

### Deploy

```bash
cd infra
pip install -r requirements.txt
cdk bootstrap   # first time only
cdk deploy
```

The CDK stack provisions:
- ECR image built from `Dockerfile`
- IAM execution role with least-privilege permissions
- AWS Secrets Manager secret (populate your API keys here post-deploy)
- CloudWatch log group (`/aws/agentcore/trading-agent`)

After deploying, update the secret in Secrets Manager with your API keys:

```bash
aws secretsmanager put-secret-value \
  --secret-id trading-agent/secrets \
  --secret-string '{"ALPACA_API_KEY":"...","ALPACA_SECRET_KEY":"...","SEARCH_API_KEY":"...","ANTHROPIC_API_KEY":"..."}'
```

---

## Environment Variables Reference

| Variable | Description | Required |
|---|---|---|
| `ALPACA_API_KEY` | Alpaca Markets API key | Yes |
| `ALPACA_SECRET_KEY` | Alpaca Markets secret key | Yes |
| `ALPACA_BASE_URL` | Alpaca base URL | Yes |
| `SEARCH_API_KEY` | Tavily API key | Yes |
| `ANTHROPIC_API_KEY` | Anthropic API key | Yes |
| `LOG_LEVEL` | Logging level (default: `INFO`) | No |

---

## Disclaimer

This tool is for **educational and research purposes only**. It does not constitute financial advice. Always do your own due diligence before trading options.
