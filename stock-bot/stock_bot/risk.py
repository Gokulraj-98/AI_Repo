from __future__ import annotations


def position_size(capital: float, risk_pct: float, entry: float, stop_loss: float) -> int:
    risk_amount = capital * (risk_pct / 100)
    per_share_risk = max(entry - stop_loss, 0.01)
    qty = int(risk_amount // per_share_risk)
    max_affordable = int(capital // entry)
    return max(0, min(qty, max_affordable))


def can_take_trade(trades_taken_today: int, max_trades_per_day: int) -> bool:
    return trades_taken_today < max_trades_per_day
