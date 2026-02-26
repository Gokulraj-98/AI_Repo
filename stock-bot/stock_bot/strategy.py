from __future__ import annotations

from statistics import mean

from stock_bot.models import BreakoutSignal, Candle


class BreakoutStrategy:
    def __init__(
        self,
        lookback: int = 20,
        min_volume_multiplier: float = 1.5,
        target_r_multiple: float = 2.0,
        stop_loss_pct: float = 1.2,
    ) -> None:
        self.lookback = lookback
        self.min_volume_multiplier = min_volume_multiplier
        self.target_r_multiple = target_r_multiple
        self.stop_loss_pct = stop_loss_pct

    def detect(self, candles: list[Candle]) -> BreakoutSignal | None:
        if len(candles) < self.lookback + 1:
            return None

        window = candles[-(self.lookback + 1) : -1]
        current = candles[-1]

        highest_high = max(c.high for c in window)
        avg_volume = mean(c.volume for c in window)

        breakout = current.close > highest_high
        volume_ok = current.volume >= avg_volume * self.min_volume_multiplier

        if not (breakout and volume_ok):
            return None

        entry = current.close
        stop_loss = entry * (1 - self.stop_loss_pct / 100)
        risk = entry - stop_loss
        target = entry + risk * self.target_r_multiple
        confidence = min(0.99, 0.6 + (current.volume / max(avg_volume, 1.0) - 1) * 0.1)

        return BreakoutSignal(
            symbol=current.symbol,
            entry_price=round(entry, 2),
            stop_loss=round(stop_loss, 2),
            target=round(target, 2),
            confidence=round(confidence, 2),
        )
