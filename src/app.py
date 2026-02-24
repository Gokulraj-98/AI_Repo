"""Streamlit UI for NSE quarterly EPS prediction."""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

from quarter_predictor import run_prediction


st.set_page_config(page_title="NSE Quarterly Predictor", page_icon="📈", layout="wide")
st.title("📈 NSE Quarterly Results Predictor")
st.caption("Predict next-quarter EPS using financial history + news sentiment")

with st.sidebar:
    st.header("Configuration")
    api_key_input = st.text_input(
        "NewsAPI Key",
        value=os.getenv("NEWS_API_KEY", ""),
        type="password",
        help="Used to fetch company news from NewsAPI",
    )
    use_session_key = st.checkbox(
        "Use this API key for current run",
        value=True,
        help="If unchecked, app uses NEWS_API_KEY from environment",
    )

col1, col2 = st.columns(2)
with col1:
    ticker = st.text_input("NSE Ticker", value="TCS.NS", help="Example: INFY.NS, TCS.NS")
with col2:
    company = st.text_input(
        "Company Name for News Search", value="Tata Consultancy Services"
    )

col3, col4 = st.columns(2)
with col3:
    lookback_quarters = st.number_input(
        "Lookback Quarters", min_value=6, max_value=40, value=12, step=1
    )
with col4:
    news_max_pages = st.number_input(
        "News Pages per Quarter", min_value=1, max_value=5, value=2, step=1
    )

run = st.button("Run Prediction", type="primary")

if run:
    with st.spinner("Fetching data and training model..."):
        try:
            active_api_key = api_key_input if use_session_key else None
            result, dataset = run_prediction(
                ticker=ticker.strip(),
                company_name=company.strip(),
                lookback_quarters=int(lookback_quarters),
                news_max_pages=int(news_max_pages),
                api_key=active_api_key,
            )
        except Exception as exc:
            st.error(f"Prediction failed: {exc}")
        else:
            st.success("Prediction complete")

            metric_cols = st.columns(4)
            metric_cols[0].metric("Predicted Next EPS", f"{result['predicted_next_quarter_eps']:.4f}")
            metric_cols[1].metric("Latest EPS", f"{result['latest_eps']:.4f}")
            metric_cols[2].metric("MAE", f"{result['mae']:.4f}")
            metric_cols[3].metric("R²", f"{result['r2']:.4f}")

            st.subheader("Model Details")
            st.json(result)

            st.subheader("Engineered Quarterly Dataset")
            display_df = dataset.copy()
            display_df["quarter_end"] = pd.to_datetime(display_df["quarter_end"]).dt.date
            st.dataframe(display_df, use_container_width=True)
