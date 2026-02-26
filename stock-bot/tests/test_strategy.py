from stock_bot.models import Candle
from stock_bot.strategy import BreakoutStrategy


def test_breakout_detected_on_price_and_volume_confirmation() -> None:
    strategy = BreakoutStrategy(lookback=5, min_volume_multiplier=1.2)
    candles = [
        Candle(symbol="ABC", high=100, low=95, close=99, volume=1000),
        Candle(symbol="ABC", high=101, low=96, close=100, volume=1000),
        Candle(symbol="ABC", high=102, low=98, close=101, volume=1000),
        Candle(symbol="ABC", high=103, low=99, close=102, volume=1000),
        Candle(symbol="ABC", high=104, low=100, close=103, volume=1000),
        Candle(symbol="ABC", high=110, low=104, close=109, volume=1500),
    ]

    signal = strategy.detect(candles)

    assert signal is not None
    assert signal.symbol == "ABC"
    assert signal.entry_price == 109


def test_breakout_rejected_when_volume_is_weak() -> None:
    strategy = BreakoutStrategy(lookback=5, min_volume_multiplier=2.0)
    candles = [
        Candle(symbol="ABC", high=100, low=95, close=99, volume=1000),
        Candle(symbol="ABC", high=101, low=96, close=100, volume=1000),
        Candle(symbol="ABC", high=102, low=98, close=101, volume=1000),
        Candle(symbol="ABC", high=103, low=99, close=102, volume=1000),
        Candle(symbol="ABC", high=104, low=100, close=103, volume=1000),
        Candle(symbol="ABC", high=110, low=104, close=109, volume=1500),
    ]

    signal = strategy.detect(candles)

    assert signal is None
