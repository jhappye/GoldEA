from dataclasses import dataclass
import os


def _to_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    telegram_enabled: bool = _to_bool(os.getenv("TELEGRAM_ENABLED"), False)
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "mock_telegram_token")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "mock_chat_id")
    report_log_file: str = os.getenv("REPORT_LOG_FILE", "data/daily_reports.log")


settings = Settings()
