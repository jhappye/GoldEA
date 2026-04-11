import pandas as pd

from gold_ai.strategy.signal import generate_signal


def test_generate_buy_signal() -> None:
    row = pd.Series({"close": 2200, "ma20": 2150, "rsi": 58, "macd": 2.0, "macd_signal": 1.0})
    signal = generate_signal(0.7, row)
    assert signal.signal == "BUY"


def test_generate_hold_signal() -> None:
    row = pd.Series({"close": 2200, "ma20": 2200, "rsi": 50, "macd": 0.0, "macd_signal": 0.0})
    signal = generate_signal(0.5, row)
    assert signal.signal == "HOLD"
