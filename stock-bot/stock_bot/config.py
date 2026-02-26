from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:  # optional dependency
    def load_dotenv() -> None:
        return None


load_dotenv()


@dataclass(frozen=True)
class Settings:
    trading_mode: str
    upstox_api_key: str
    upstox_api_secret: str
    upstox_access_token: str
    openai_api_key: str
    llm_model: str
    capital: float
    risk_per_trade_pct: float
    max_trades_per_day: int
    min_trades_per_day: int
    watchlist: list[str]
    breakout_lookback: int
    min_volume_multiplier: float
    target_r_multiple: float
    stop_loss_pct: float


def load_settings() -> Settings:
    return Settings(
        trading_mode=os.getenv("TRADING_MODE", "dry-run"),
        upstox_api_key=os.getenv("UPSTOX_API_KEY", ""),
        upstox_api_secret=os.getenv("UPSTOX_API_SECRET", ""),
        upstox_access_token=os.getenv("UPSTOX_ACCESS_TOKEN", ""),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        capital=float(os.getenv("CAPITAL", "100000")),
        risk_per_trade_pct=float(os.getenv("RISK_PER_TRADE_PCT", "1.0")),
        max_trades_per_day=int(os.getenv("MAX_TRADES_PER_DAY", "2")),
        min_trades_per_day=int(os.getenv("MIN_TRADES_PER_DAY", "1")),
        watchlist=[s.strip() for s in os.getenv("WATCHLIST", "").split(",") if s.strip()],
        breakout_lookback=int(os.getenv("BREAKOUT_LOOKBACK", "20")),
        min_volume_multiplier=float(os.getenv("MIN_VOLUME_MULTIPLIER", "1.5")),
        target_r_multiple=float(os.getenv("TARGET_R_MULTIPLE", "2.0")),
        stop_loss_pct=float(os.getenv("STOP_LOSS_PCT", "1.2")),
    )
