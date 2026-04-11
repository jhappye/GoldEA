from __future__ import annotations

from pathlib import Path

import pandas as pd

from gold_ai.data.providers import GoldPriceProvider


class HistoricalPriceRepository:
    def __init__(self, csv_path: str = "data/xauusd_real.csv") -> None:
        self.csv_path = Path(csv_path)

    def load_or_mock(self, periods: int = 720) -> pd.DataFrame:
        if self.csv_path.exists():
            df = pd.read_csv(self.csv_path)
            if "close" not in df.columns:
                raise ValueError("CSV must include 'close' column")
            return df[["close"]].copy()

        return GoldPriceProvider().get_price_history(periods=periods)[["close"]]
