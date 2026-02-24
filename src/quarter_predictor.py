"""Predict next-quarter EPS for NSE stocks using quarterly data + recent news sentiment."""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from datetime import datetime
from typing import List

import numpy as np
import pandas as pd
import requests
import yfinance as yf
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


@dataclass
class QuarterlySample:
    quarter_end: pd.Timestamp
    eps: float
    prev_eps: float
    news_sentiment: float
    news_count: int


class NewsSentimentClient:
    """Fetch news and compute sentiment."""

    def __init__(self, api_key: str, max_pages: int = 2) -> None:
        self.api_key = api_key
        self.max_pages = max_pages
        self.sentiment = SentimentIntensityAnalyzer()

    def _newsapi_request(self, query: str, date_from: str, date_to: str, page: int) -> dict:
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": query,
            "from": date_from,
            "to": date_to,
            "sortBy": "relevancy",
            "language": "en",
            "pageSize": 100,
            "page": page,
            "apiKey": self.api_key,
        }
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        if payload.get("status") != "ok":
            raise RuntimeError(f"NewsAPI error: {payload}")
        return payload

    def sentiment_for_window(
        self, company_name: str, date_from: pd.Timestamp, date_to: pd.Timestamp
    ) -> tuple[float, int]:
        scores: List[float] = []
        articles_seen = 0
        for page in range(1, self.max_pages + 1):
            payload = self._newsapi_request(
                query=company_name,
                date_from=date_from.strftime("%Y-%m-%d"),
                date_to=date_to.strftime("%Y-%m-%d"),
                page=page,
            )
            articles = payload.get("articles", [])
            if not articles:
                break

            for article in articles:
                text = " ".join(
                    str(article.get(field, ""))
                    for field in ("title", "description", "content")
                ).strip()
                if not text:
                    continue
                compound = self.sentiment.polarity_scores(text)["compound"]
                scores.append(compound)
                articles_seen += 1

        if not scores:
            return 0.0, 0
        return float(np.mean(scores)), articles_seen


class QuarterlyPredictor:
    """Build training set and predict next-quarter EPS."""

    def __init__(
        self,
        ticker: str,
        company_name: str,
        lookback_quarters: int,
        news_client: NewsSentimentClient,
    ) -> None:
        self.ticker = ticker
        self.company_name = company_name
        self.lookback_quarters = lookback_quarters
        self.news_client = news_client

    def _load_eps_series(self) -> pd.Series:
        stock = yf.Ticker(self.ticker)
        income_stmt = stock.quarterly_income_stmt
        if income_stmt.empty:
            raise ValueError(f"No quarterly income statement available for {self.ticker}")

        eps_row_candidates = ["Diluted EPS", "Basic EPS"]
        eps_row = None
        for candidate in eps_row_candidates:
            if candidate in income_stmt.index:
                eps_row = candidate
                break

        if eps_row is None:
            raise ValueError(
                f"EPS row not found for {self.ticker}. Available rows: {list(income_stmt.index)[:8]}..."
            )

        eps_series = income_stmt.loc[eps_row].dropna().sort_index()
        if len(eps_series) < 6:
            raise ValueError(
                f"Not enough EPS history for {self.ticker}; found {len(eps_series)} quarters"
            )

        return eps_series.tail(self.lookback_quarters)

    def build_dataset(self) -> pd.DataFrame:
        eps_series = self._load_eps_series()
        quarters = list(eps_series.index)

        samples: List[QuarterlySample] = []
        for idx in range(1, len(quarters)):
            quarter_end = pd.Timestamp(quarters[idx])
            prev_quarter_end = pd.Timestamp(quarters[idx - 1])

            sentiment, count = self.news_client.sentiment_for_window(
                company_name=self.company_name,
                date_from=prev_quarter_end,
                date_to=quarter_end,
            )

            sample = QuarterlySample(
                quarter_end=quarter_end,
                eps=float(eps_series.loc[quarter_end]),
                prev_eps=float(eps_series.loc[prev_quarter_end]),
                news_sentiment=sentiment,
                news_count=count,
            )
            samples.append(sample)

        df = (
            pd.DataFrame([s.__dict__ for s in samples])
            .sort_values("quarter_end")
            .reset_index(drop=True)
        )
        return df

    def train_and_predict(self, dataset: pd.DataFrame) -> dict:
        if len(dataset) < 5:
            raise ValueError("Not enough training samples after feature engineering.")

        features = dataset[["prev_eps", "news_sentiment", "news_count"]]
        target = dataset["eps"]

        x_train, x_test, y_train, y_test = train_test_split(
            features, target, test_size=0.3, random_state=42
        )

        model = RandomForestRegressor(n_estimators=300, random_state=42)
        model.fit(x_train, y_train)
        predictions = model.predict(x_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        r2 = r2_score(y_test, predictions)

        latest = dataset.iloc[-1]
        next_input = pd.DataFrame(
            [
                {
                    "prev_eps": latest["eps"],
                    "news_sentiment": latest["news_sentiment"],
                    "news_count": latest["news_count"],
                }
            ]
        )
        next_eps_pred = float(model.predict(next_input)[0])

        return {
            "mae": float(mae),
            "rmse": float(rmse),
            "r2": float(r2),
            "latest_quarter": str(pd.Timestamp(latest["quarter_end"]).date()),
            "latest_eps": float(latest["eps"]),
            "predicted_next_quarter_eps": next_eps_pred,
            "samples_used": int(len(dataset)),
        }


def run_prediction(
    ticker: str,
    company_name: str,
    lookback_quarters: int = 12,
    news_max_pages: int = 2,
    api_key: str | None = None,
) -> tuple[dict, pd.DataFrame]:
    """Run full prediction workflow and return result + engineered dataset."""
    resolved_api_key = api_key or os.getenv("NEWS_API_KEY")
    if not resolved_api_key:
        raise EnvironmentError("Set NEWS_API_KEY in environment before running the script.")

    news_client = NewsSentimentClient(api_key=resolved_api_key, max_pages=news_max_pages)
    predictor = QuarterlyPredictor(
        ticker=ticker,
        company_name=company_name,
        lookback_quarters=lookback_quarters,
        news_client=news_client,
    )

    dataset = predictor.build_dataset()
    result = predictor.train_and_predict(dataset)
    return result, dataset


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Predict NSE stock quarterly EPS from news sentiment."
    )
    parser.add_argument("--ticker", required=True, help="NSE ticker with suffix, e.g. INFY.NS")
    parser.add_argument("--company", required=True, help="Company name for news query")
    parser.add_argument("--lookback-quarters", type=int, default=12)
    parser.add_argument("--news-max-pages", type=int, default=2)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result, _dataset = run_prediction(
        ticker=args.ticker,
        company_name=args.company,
        lookback_quarters=args.lookback_quarters,
        news_max_pages=args.news_max_pages,
    )

    print("\n=== NSE Quarterly EPS Prediction ===")
    print(f"Generated at: {datetime.utcnow().isoformat()}Z")
    for key, value in result.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
