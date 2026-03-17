from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class ScoreResult:
    real_rate: float
    weighted_score: float
    probability: float
    trend: str


def normalize(value: float, lower: float, upper: float) -> float:
    clipped = max(lower, min(value, upper))
    return ((clipped - lower) / (upper - lower)) * 2 - 1


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def score_market(
    yield_rate: float,
    inflation: float,
    etf_flow: float,
    dxy: float,
    news_sentiment: float,
) -> ScoreResult:
    real_rate = yield_rate - inflation

    real_rate_component = -normalize(real_rate, -1.0, 3.0)
    etf_component = normalize(etf_flow, -30.0, 30.0)
    dxy_component = -normalize(dxy, 98.0, 110.0)
    news_component = normalize(news_sentiment, -1.0, 1.0)

    weighted = (
        real_rate_component * 0.4
        + etf_component * 0.3
        + dxy_component * 0.2
        + news_component * 0.1
    )

    probability = sigmoid(weighted * 3)
    trend = "bullish" if probability >= 0.5 else "bearish"
    return ScoreResult(
        real_rate=round(real_rate, 4),
        weighted_score=round(weighted, 4),
        probability=round(probability, 4),
        trend=trend,
    )
