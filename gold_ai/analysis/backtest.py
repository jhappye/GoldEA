from __future__ import annotations

from dataclasses import dataclass
import math

import pandas as pd

from gold_ai.analysis.indicators import build_indicator_frame


@dataclass
class BacktestResult:
    total_return: float
    annualized_return: float
    sharpe: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    trades: int

    def to_dict(self) -> dict:
        return {
            "total_return": round(self.total_return, 4),
            "annualized_return": round(self.annualized_return, 4),
            "sharpe": round(self.sharpe, 4),
            "max_drawdown": round(self.max_drawdown, 4),
            "win_rate": round(self.win_rate, 4),
            "profit_factor": round(self.profit_factor, 4),
            "trades": self.trades,
        }


def _build_probabilities(frame: pd.DataFrame) -> pd.Series:
    price_vs_ma = (frame["close"] - frame["ma20"]) / frame["close"].replace(0, 1e-9)
    rsi_bias = (frame["rsi"] - 50) / 50
    macd_bias = (frame["macd"] - frame["macd_signal"]) / frame["close"].replace(0, 1e-9)

    score = price_vs_ma * 5 + rsi_bias * 0.7 + macd_bias * 80
    return score.apply(lambda x: 1 / (1 + math.exp(-x)))


def run_backtest(price_df: pd.DataFrame) -> BacktestResult:
    frame = build_indicator_frame(price_df).dropna().reset_index(drop=True)
    if len(frame) < 40:
        return BacktestResult(0, 0, 0, 0, 0, 0, 0)

    probabilities = _build_probabilities(frame)
    frame["prob"] = probabilities

    frame["position"] = 0
    frame.loc[frame["prob"] > 0.6, "position"] = 1
    frame.loc[frame["prob"] < 0.4, "position"] = -1
    frame["position"] = frame["position"].replace(0, method="ffill").fillna(0)

    frame["ret"] = frame["close"].pct_change().fillna(0)
    frame["strategy_ret"] = frame["position"].shift(1).fillna(0) * frame["ret"]

    equity = (1 + frame["strategy_ret"]).cumprod()
    total_return = float(equity.iloc[-1] - 1)

    periods = len(frame)
    annualized_return = float((equity.iloc[-1] ** (252 / max(periods, 1))) - 1)

    std = frame["strategy_ret"].std()
    sharpe = float((frame["strategy_ret"].mean() / std) * math.sqrt(252)) if std and std > 0 else 0.0

    rolling_max = equity.cummax()
    drawdown = (equity / rolling_max) - 1
    max_drawdown = float(drawdown.min())

    trades = int((frame["position"].diff().abs() > 0).sum())
    trade_rets = frame.loc[frame["position"].diff().abs() > 0, "strategy_ret"]
    wins = trade_rets[trade_rets > 0]
    losses = trade_rets[trade_rets < 0]
    win_rate = float(len(wins) / len(trade_rets)) if len(trade_rets) else 0.0
    profit_factor = float(wins.sum() / abs(losses.sum())) if len(losses) and abs(losses.sum()) > 0 else 0.0

    return BacktestResult(
        total_return=total_return,
        annualized_return=annualized_return,
        sharpe=sharpe,
        max_drawdown=max_drawdown,
        win_rate=win_rate,
        profit_factor=profit_factor,
        trades=trades,
    )
