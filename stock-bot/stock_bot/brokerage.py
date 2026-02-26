from __future__ import annotations

from stock_bot.models import BrokerageEstimate


class IndianEquityBrokerage:
    """Approximate brokerage for delivery/intraday style cost checks.

    The values here are simplified defaults and should be calibrated from your
    latest Upstox pricing sheet.
    """

    def __init__(self, brokerage_rate: float = 0.0003, charges_buffer: float = 0.0005) -> None:
        self.brokerage_rate = brokerage_rate
        self.charges_buffer = charges_buffer

    def estimate_round_trip(
        self,
        buy_price: float,
        sell_price: float,
        quantity: int,
    ) -> BrokerageEstimate:
        buy_turnover = buy_price * quantity
        sell_turnover = sell_price * quantity
        turnover = buy_turnover + sell_turnover

        gross_pnl = (sell_price - buy_price) * quantity
        brokerage = turnover * self.brokerage_rate
        other_charges = turnover * self.charges_buffer
        total_charges = brokerage + other_charges

        return BrokerageEstimate(
            gross_pnl=gross_pnl,
            total_charges=total_charges,
            net_pnl=gross_pnl - total_charges,
        )
