from __future__ import annotations

import pandas as pd


def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, 1e-9)
    return 100 - (100 / (1 + rs))


def calculate_macd(df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    ema_12 = df["close"].ewm(span=12, adjust=False).mean()
    ema_26 = df["close"].ewm(span=26, adjust=False).mean()
    macd_line = ema_12 - ema_26
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    return macd_line, signal_line


def build_indicator_frame(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame["ma20"] = frame["close"].rolling(window=20, min_periods=20).mean()
    frame["rsi"] = calculate_rsi(frame)
    macd_line, signal_line = calculate_macd(frame)
    frame["macd"] = macd_line
    frame["macd_signal"] = signal_line
    return frame
