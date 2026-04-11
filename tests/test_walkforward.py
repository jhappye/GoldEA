import pandas as pd

from gold_ai.analysis.walkforward import run_walkforward


def test_walkforward_summary_keys() -> None:
    prices = pd.DataFrame({"close": [2000 + i * 0.3 for i in range(400)]})
    result = run_walkforward(prices, train_size=180, test_size=40).to_dict()
    assert {"slices", "avg_total_return", "avg_sharpe", "worst_drawdown", "num_slices"}.issubset(result.keys())
    assert result["num_slices"] >= 1
