from __future__ import annotations

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from gold_ai.backend.services import TradingIntelService


scheduler = BackgroundScheduler(timezone="UTC")


def run_daily_job() -> None:
    service = TradingIntelService()
    result = service.get_latest_analysis(force_refresh=True)
    service.save_report_to_log(result["report"])
    service.push_to_telegram(result["report"])


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(run_daily_job, CronTrigger(hour=0, minute=5), id="daily_gold_report", replace_existing=True)
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
