from dataclasses import dataclass
import os


def _to_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _to_int(value: str, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


@dataclass
class Settings:
    telegram_enabled: bool = _to_bool(os.getenv("TELEGRAM_ENABLED"), False)
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "mock_telegram_token")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "mock_chat_id")
    report_log_file: str = os.getenv("REPORT_LOG_FILE", "data/daily_reports.log")
    analysis_cache_seconds: int = _to_int(os.getenv("ANALYSIS_CACHE_SECONDS"), 60)
    mt5_api_token: str = os.getenv("MT5_API_TOKEN", "change_me_mt5_token")


settings = Settings()
