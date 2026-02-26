from __future__ import annotations

import argparse
from dataclasses import asdict

from stock_bot.brokerage import IndianEquityBrokerage
from stock_bot.config import load_settings
from stock_bot.llm_engine import LLMTradeReasoner
from stock_bot.risk import can_take_trade, position_size
from stock_bot.strategy import BreakoutStrategy
from stock_bot.upstox_client import UpstoxClient


def run_cycle(mode: str | None = None) -> list[dict]:
    settings = load_settings()
    trading_mode = mode or settings.trading_mode

    upstox = UpstoxClient(settings.upstox_api_key, settings.upstox_access_token)
    strategy = BreakoutStrategy(
        lookback=settings.breakout_lookback,
        min_volume_multiplier=settings.min_volume_multiplier,
        target_r_multiple=settings.target_r_multiple,
        stop_loss_pct=settings.stop_loss_pct,
    )
    brokerage = IndianEquityBrokerage()
    reasoner = LLMTradeReasoner(settings.openai_api_key, settings.llm_model)

    trades_taken = 0
    executions: list[dict] = []

    for symbol in settings.watchlist:
        if not can_take_trade(trades_taken, settings.max_trades_per_day):
            break

        candles = upstox.get_recent_candles(symbol)
        signal = strategy.detect(candles)
        if not signal:
            continue

        qty = position_size(settings.capital, settings.risk_per_trade_pct, signal.entry_price, signal.stop_loss)
        if qty <= 0:
            continue

        pnl_est = brokerage.estimate_round_trip(signal.entry_price, signal.target, qty)
        decision = reasoner.review_signal(signal, pnl_est.net_pnl)

        if decision.action != "BUY":
            continue

        side = "BUY"
        execution = {
            "mode": trading_mode,
            "symbol": symbol,
            "qty": qty,
            "signal": asdict(signal),
            "decision": asdict(decision),
            "brokerage_estimate": asdict(pnl_est),
        }

        if trading_mode == "live":
            execution["order"] = upstox.place_market_order(symbol, qty, side)
        else:
            execution["order"] = {"status": "dry-run", "side": side, "qty": qty}

        executions.append(execution)
        trades_taken += 1

    return executions


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Stock Bot trading cycle")
    parser.add_argument("--mode", default=None, choices=["dry-run", "live"], help="Override trading mode")
    args = parser.parse_args()

    executions = run_cycle(mode=args.mode)
    print(f"Trades executed: {len(executions)}")
    for item in executions:
        print(item)


if __name__ == "__main__":
    main()
