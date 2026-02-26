from __future__ import annotations

import random
from dataclasses import dataclass


from stock_bot.models import Candle


@dataclass
class UpstoxClient:
    api_key: str
    access_token: str
    base_url: str = "https://api.upstox.com/v2"

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json",
        }

    def get_recent_candles(self, symbol: str, count: int = 30) -> list[Candle]:
        # TODO: Replace with real historical endpoint mapping for NSE symbols.
        # This synthetic data allows local dry-run workflows.
        candles: list[Candle] = []
        price = random.uniform(200, 2000)
        for _ in range(count):
            drift = random.uniform(-0.02, 0.03)
            close = max(10, price * (1 + drift))
            high = close * random.uniform(1.0, 1.01)
            low = close * random.uniform(0.99, 1.0)
            volume = random.uniform(100000, 1000000)
            candles.append(Candle(symbol=symbol, high=high, low=low, close=close, volume=volume))
            price = close
        return candles

    def place_market_order(self, symbol: str, quantity: int, side: str) -> dict:
        # TODO: Wire to real Upstox order placement API.
        payload = {
            "symbol": symbol,
            "quantity": quantity,
            "side": side,
            "order_type": "MARKET",
            "product": "I",
        }
        if not self.access_token:
            return {"status": "simulated", "payload": payload}

        return {"status": "queued", "payload": payload}
