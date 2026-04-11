import pandas as pd

from gold_ai.analysis.backtest import run_backtest


def test_backtest_returns_metrics() -> None:
    prices = pd.DataFrame(
        {
            "close": [2000 + i * 0.5 for i in range(120)],
        }
    )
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
