from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Candle:
    symbol: str
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class BreakoutSignal:
    symbol: str
    entry_price: float
    stop_loss: float
    target: float
    confidence: float


@dataclass(frozen=True)
class TradeDecision:
    symbol: str
    action: str
    reason: str
    confidence: float


@dataclass(frozen=True)
class BrokerageEstimate:
    gross_pnl: float
    total_charges: float
    net_pnl: float
