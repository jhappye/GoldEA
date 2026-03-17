from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from gold_ai.backend.services import TradingIntelService
from gold_ai.scheduler.daily_job import run_daily_job, start_scheduler, stop_scheduler


app = FastAPI(title="Gold AI Trading Intel", version="1.0.0")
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
def predict() -> dict:
    result = service.run_analysis()
    return {
        "price": result["price"],
        "probability": result["probability"],
        "trend": result["trend"],
    }


@app.get("/signal")
def signal() -> dict:
    result = service.run_analysis()
    return result["signal"]


@app.get("/report", response_class=PlainTextResponse)
def report() -> str:
    result = service.run_analysis()
    return result["report"]


@app.post("/run-daily-job")
def run_job_now() -> dict:
    run_daily_job()
    return {"status": "ok", "message": "Daily report generated."}
