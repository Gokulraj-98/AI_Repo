# Stock Bot

Autonomous breakout-trading agent scaffold for Upstox with an LLM-assisted decision layer.

> ⚠️ **Important**: This project is provided for educational purposes. Live trading is risky. You are responsible for regulatory compliance, strategy validation, and risk controls before using real funds.

## What this project does

- Scans a watchlist for breakout candidates.
- Uses deterministic filters first (volume + breakout conditions).
- Invokes an LLM reasoning layer for critical/logical final checks.
- Accounts for brokerage and charges before deciding expected net edge.
- Restricts trading frequency to **1–2 trades/day**.
- Supports automated entry and exit execution through Upstox integration points.

## Project structure

```text
stock_bot/
  config.py            # Environment configuration
  models.py            # Dataclasses for market/trade entities
  strategy.py          # Breakout signal logic
  llm_engine.py        # LLM decision support
  brokerage.py         # Cost estimation helpers
  risk.py              # Position sizing and guardrails
  upstox_client.py     # Upstox API wrapper scaffold
  engine.py            # Main orchestration loop
  scheduler.py         # Daily scheduling entrypoint
tests/
  test_strategy.py
  test_brokerage.py
```

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure env vars:

```bash
cp .env.example .env
```

4. Run a dry-run trading cycle:

```bash
python -m stock_bot.engine --mode dry-run
```

5. Run tests:

```bash
pytest -q
```

## Notes for production hardening

- Add full Upstox OAuth2 token refresh flow.
- Replace sample data fetch methods with real market-data endpoints.
- Add durable persistence (PostgreSQL/Redis) for positions/orders.
- Add observability (structured logs, alerts, dashboards).
- Perform paper-trading and long backtest before enabling live mode.
