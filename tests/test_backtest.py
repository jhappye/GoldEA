from pathlib import Path

import pandas as pd

from gold_ai.analysis.backtest import run_backtest


def test_backtest_returns_metrics() -> None:
    fixture = Path(__file__).parent / "fixtures" / "xauusd_sample.csv"
    prices = pd.read_csv(fixture)

    result = run_backtest(prices).to_dict()
    expected_keys = {
        "total_return",
        "annualized_return",
        "sharpe",
        "max_drawdown",
        "win_rate",
        "profit_factor",
        "trades",
    }
    assert expected_keys.issubset(result.keys())
    assert result["trades"] >= 0
