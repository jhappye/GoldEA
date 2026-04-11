from gold_ai.analysis.scoring import score_market


def test_score_market_probability_range() -> None:
    result = score_market(
        yield_rate=4.2,
        inflation=2.8,
        etf_flow=10,
        dxy=102,
        news_sentiment=0.4,
    )
    assert 0 <= result.probability <= 1
    assert result.trend in {"bullish", "bearish"}


def test_real_rate_calculation() -> None:
    result = score_market(
        yield_rate=4.0,
        inflation=2.5,
        etf_flow=0,
        dxy=104,
        news_sentiment=0,
    )
    assert result.real_rate == 1.5
