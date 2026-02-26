from stock_bot.brokerage import IndianEquityBrokerage


def test_brokerage_net_pnl_is_less_than_gross() -> None:
    calc = IndianEquityBrokerage(brokerage_rate=0.0003, charges_buffer=0.0005)
    estimate = calc.estimate_round_trip(buy_price=100, sell_price=105, quantity=10)

    assert estimate.gross_pnl == 50
    assert estimate.total_charges > 0
    assert estimate.net_pnl < estimate.gross_pnl
