from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import requests

from gold_ai.analysis.indicators import build_indicator_frame
from gold_ai.analysis.scoring import score_market
from gold_ai.backend.config import settings
from gold_ai.data.providers import MarketDataService
from gold_ai.strategy.signal import generate_signal


class TradingIntelService:
    def __init__(self) -> None:
        self.data_service = MarketDataService()

    def run_analysis(self) -> dict:
        snapshot = self.data_service.get_snapshot()
        indicator_df = build_indicator_frame(snapshot.history)
        latest = indicator_df.iloc[-1].fillna(method="bfill").fillna(method="ffill")

        score = score_market(
            yield_rate=snapshot.us_10y_yield,
            inflation=snapshot.inflation,
            etf_flow=snapshot.etf_flow_tons,
            dxy=snapshot.dxy,
            news_sentiment=snapshot.news_sentiment,
        )
        signal = generate_signal(score.probability, latest)

        report = self._build_report(snapshot, latest.to_dict(), score.probability, score.trend, asdict(signal), score.real_rate)
        return {
            "price": snapshot.price,
            "probability": score.probability,
            "trend": score.trend,
            "signal": asdict(signal),
            "report": report,
        }

    def _build_report(
        self,
        snapshot,
        indicators: dict,
        probability: float,
        trend: str,
        signal: dict,
        real_rate: float,
    ) -> str:
        return (
            f"[{datetime.utcnow().isoformat()} UTC] Gold AI Daily Report\\n"
            f"Current Price: {snapshot.price}\\n"
            f"Bullish Probability: {probability * 100:.2f}%\\n"
            f"Trend: {trend.upper()}\\n"
            f"Signal: {signal['signal']} | Entry: {signal['entry']} | SL: {signal['stop_loss']} | TP: {signal['target']}\\n"
            f"Real Rate (10Y - Inflation): {real_rate:.2f}\\n"
            f"ETF Flow: {snapshot.etf_flow_tons} tons | DXY: {snapshot.dxy} | News Sentiment: {snapshot.news_sentiment}\\n"
            f"Indicators => MA20: {indicators.get('ma20', 0):.2f}, RSI: {indicators.get('rsi', 0):.2f}, "
            f"MACD: {indicators.get('macd', 0):.4f}, MACD Signal: {indicators.get('macd_signal', 0):.4f}"
        )

    def save_report_to_log(self, report: str) -> None:
        path = Path(settings.report_log_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fp:
            fp.write(report + "\\n" + "-" * 80 + "\\n")

    def push_to_telegram(self, report: str) -> bool:
        if not settings.telegram_enabled:
            return False

        api_url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
        payload = {"chat_id": settings.telegram_chat_id, "text": report}
        response = requests.post(api_url, json=payload, timeout=10)
        return response.ok
