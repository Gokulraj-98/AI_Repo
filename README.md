# NSE Quarterly Results Predictor (News + Financials)

This project predicts upcoming quarterly EPS for NSE-listed stocks by combining:

- Historical quarterly financial data (via `yfinance`)
- Company news sentiment (via NewsAPI + VADER sentiment)
- A regression model (`RandomForestRegressor`)

You can run it either as:

- **CLI script** (`src/quarter_predictor.py`)
- **Web UI** (`src/app.py` with Streamlit)

## 1) Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) API key setup

Get a NewsAPI key from https://newsapi.org/ and set it:

```bash
export NEWS_API_KEY="your_api_key"
```

> You can also paste the API key directly inside the Streamlit UI.

## 3) Run with UI (recommended)

```bash
streamlit run src/app.py
```

Open the local URL shown by Streamlit (usually `http://localhost:8501`) and fill:

- **NSE Ticker** (e.g., `INFY.NS`, `TCS.NS`, `RELIANCE.NS`)
- **Company Name for News Search** (e.g., `Infosys`, `Tata Consultancy Services`)
- Optional settings (`Lookback Quarters`, `News Pages per Quarter`)

Click **Run Prediction** to see:

- Predicted next-quarter EPS
- Latest EPS
- Model metrics (MAE, R²)
- Engineered quarterly dataset table

## 4) Run with CLI

```bash
python src/quarter_predictor.py --ticker TCS.NS --company "Tata Consultancy Services"
```

Optional flags:

- `--lookback-quarters` (default `12`)
- `--news-max-pages` (default `2`)

## Workflow summary

1. Load quarterly EPS from Yahoo Finance (`yfinance`).
2. For each quarter window, fetch company news from NewsAPI.
3. Compute average VADER sentiment + article count.
4. Train `RandomForestRegressor` using `prev_eps`, `news_sentiment`, `news_count`.
5. Predict next-quarter EPS and display metrics.

## Notes for production

- Replace/augment NewsAPI with richer business feeds (NSE filings, Reuters, exchange announcements).
- Add macro/sector features and robust backtesting.
- Track model drift and retrain periodically.
