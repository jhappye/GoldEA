from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
import math
import random

import pandas as pd


@dataclass
class MarketSnapshot:
    price: float
    us_10y_yield: float
    inflation: float
    etf_flow_tons: float
    dxy: float
    news_sentiment: float
    history: pd.DataFrame


class GoldPriceProvider:
    """Mock provider that can be replaced by a real market data API."""

    def get_latest_price(self) -> float:
        base = 2185.0
        noise = random.uniform(-12.0, 12.0)
        return round(base + noise, 2)

    def get_price_history(self, periods: int = 90) -> pd.DataFrame:
        now = datetime.utcnow().date()
        prices = []
        price = 2100.0
        for i in range(periods):
            drift = 0.6
            seasonal = math.sin(i / 6) * 3
            shock = random.uniform(-8, 8)
            price = max(1800, price + drift + seasonal + shock)
            prices.append(
                {
                    "date": now - timedelta(days=(periods - i)),
                    "close": round(price, 2),
                }
            )
        return pd.DataFrame(prices)


class MacroDataProvider:
    """Mock macro provider. Replace methods with real API requests later."""

    def get_us10y_yield(self) -> float:
        return round(random.uniform(3.5, 4.8), 2)

    def get_inflation(self) -> float:
        return round(random.uniform(2.2, 3.6), 2)


class ETFDataProvider:
    """Mock ETF flow provider."""

    def get_etf_flow(self) -> float:
        return round(random.uniform(-20, 30), 2)


class DollarIndexProvider:
    """Mock DXY provider."""

    def get_dxy(self) -> float:
        return round(random.uniform(100, 107), 2)


class NewsSentimentProvider:
    """Mock sentiment provider returning value in [-1, 1]."""

    def get_sentiment(self) -> float:
        return round(random.uniform(-1, 1), 2)


class MarketDataService:
    def __init__(self) -> None:
        self.gold = GoldPriceProvider()
        self.macro = MacroDataProvider()
        self.etf = ETFDataProvider()
        self.dxy = DollarIndexProvider()
        self.news = NewsSentimentProvider()

    def get_snapshot(self) -> MarketSnapshot:
        history = self.gold.get_price_history()
        return MarketSnapshot(
            price=self.gold.get_latest_price(),
            us_10y_yield=self.macro.get_us10y_yield(),
            inflation=self.macro.get_inflation(),
            etf_flow_tons=self.etf.get_etf_flow(),
            dxy=self.dxy.get_dxy(),
            news_sentiment=self.news.get_sentiment(),
            history=history,
        )
