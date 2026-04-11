from __future__ import annotations

from dataclasses import dataclass
from statistics import mean

import pandas as pd

from gold_ai.analysis.backtest import run_backtest


@dataclass
class WalkForwardSlice:
    train_start: int
    train_end: int
    test_start: int
    test_end: int
    total_return: float
    sharpe: float
    max_drawdown: float


@dataclass
class WalkForwardResult:
    slices: list[WalkForwardSlice]

    def to_dict(self) -> dict:
        if not self.slices:
            return {
                "slices": [],
                "avg_total_return": 0.0,
                "avg_sharpe": 0.0,
                "worst_drawdown": 0.0,
                "num_slices": 0,
            }

        return {
            "slices": [s.__dict__ for s in self.slices],
            "avg_total_return": round(mean([s.total_return for s in self.slices]), 4),
            "avg_sharpe": round(mean([s.sharpe for s in self.slices]), 4),
            "worst_drawdown": round(min([s.max_drawdown for s in self.slices]), 4),
            "num_slices": len(self.slices),
        }


def run_walkforward(price_df: pd.DataFrame, train_size: int = 240, test_size: int = 60) -> WalkForwardResult:
    slices: list[WalkForwardSlice] = []

    total_len = len(price_df)
    start = 0
    while start + train_size + test_size <= total_len:
        train_end = start + train_size
        test_end = train_end + test_size

        test_df = price_df.iloc[train_end:test_end].reset_index(drop=True)
        metrics = run_backtest(test_df)

        slices.append(
            WalkForwardSlice(
                train_start=start,
                train_end=train_end,
                test_start=train_end,
                test_end=test_end,
                total_return=metrics.total_return,
                sharpe=metrics.sharpe,
                max_drawdown=metrics.max_drawdown,
            )
        )
        start += test_size

    return WalkForwardResult(slices=slices)
