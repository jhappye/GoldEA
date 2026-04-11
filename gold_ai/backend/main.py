from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from gold_ai.backend.config import settings
from gold_ai.backend.services import TradingIntelService
from gold_ai.scheduler.daily_job import run_daily_job, start_scheduler, stop_scheduler


app = FastAPI(title="Gold AI Trading Intel", version="1.1.0")
service = TradingIntelService()

frontend_dir = Path(__file__).resolve().parents[1] / "frontend"
app.mount("/frontend", StaticFiles(directory=str(frontend_dir)), name="frontend")


@app.on_event("startup")
def on_startup() -> None:
    start_scheduler()


@app.on_event("shutdown")
def on_shutdown() -> None:
    stop_scheduler()


@app.get("/")
def index() -> FileResponse:
    return FileResponse(frontend_dir / "index.html")


@app.get("/predict")
def predict(force_refresh: bool = Query(default=False)) -> dict:
    result = service.get_latest_analysis(force_refresh=force_refresh)
    return {
        "generated_at": result["generated_at"],
        "price": result["price"],
        "probability": result["probability"],
        "trend": result["trend"],
    }


@app.get("/signal")
def signal(force_refresh: bool = Query(default=False)) -> dict:
    result = service.get_latest_analysis(force_refresh=force_refresh)
    return {"generated_at": result["generated_at"], **result["signal"]}


@app.get("/report", response_class=PlainTextResponse)
def report(force_refresh: bool = Query(default=False)) -> str:
    result = service.get_latest_analysis(force_refresh=force_refresh)
    return result["report"]


@app.get("/backtest")
def backtest() -> dict:
    return service.run_backtest()


@app.get("/walkforward")
def walkforward(train_size: int = Query(default=240, ge=120), test_size: int = Query(default=60, ge=20)) -> dict:
    return service.run_walkforward(train_size=train_size, test_size=test_size)


@app.get("/mt5/signal")
def mt5_signal(token: str = Query(...), force_refresh: bool = Query(default=False)) -> dict:
    if token != settings.mt5_api_token:
        raise HTTPException(status_code=401, detail="Invalid token")

    result = service.get_latest_analysis(force_refresh=force_refresh)
    return {
        "symbol": "XAUUSD",
        "generated_at": result["generated_at"],
        "price": result["price"],
        "probability": result["probability"],
        "trend": result["trend"],
        **result["signal"],
    }


@app.get("/mt5/health")
def mt5_health() -> dict:
    return {"status": "ok", "service": "gold-ai", "version": app.version}


@app.post("/run-daily-job")
def run_job_now() -> dict:
    run_daily_job()
    return {"status": "ok", "message": "Daily report generated."}
