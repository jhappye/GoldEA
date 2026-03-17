from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class TradeSignal:
    signal: str
    entry: float
    stop_loss: float
    target: float


def is_bullish(indicators: pd.Series) -> bool:
    return bool(
        indicators["close"] > indicators["ma20"]
        and indicators["rsi"] > 50
        and indicators["macd"] > indicators["macd_signal"]
    )


def is_bearish(indicators: pd.Series) -> bool:
    return bool(
        indicators["close"] < indicators["ma20"]
        and indicators["rsi"] < 50
        and indicators["macd"] < indicators["macd_signal"]
    )


def generate_signal(probability: float, indicators: pd.Series) -> TradeSignal:
    price = float(indicators["close"])
    if probability > 0.6 and is_bullish(indicators):
        return TradeSignal(
            signal="BUY",
            entry=round(price, 2),
            stop_loss=round(price * 0.985, 2),
            target=round(price * 1.02, 2),
        )

    if probability < 0.4 and is_bearish(indicators):
        return TradeSignal(
            signal="SELL",
            entry=round(price, 2),
            stop_loss=round(price * 1.015, 2),
            target=round(price * 0.98, 2),
        )

    return TradeSignal(
        signal="HOLD",
        entry=round(price, 2),
        stop_loss=round(price * 0.99, 2),
        target=round(price * 1.01, 2),
    )
