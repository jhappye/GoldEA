#!/usr/bin/env python3
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

import requests


SOURCES = [
    "https://stooq.com/q/d/l/?s=xauusd&i=d",
    "https://stooq.com/q/d/l/?s=gc.f&i=d",
]
OUTPUT = Path("data/xauusd_real.csv")


def fetch_csv_from_sources() -> str:
    session = requests.Session()
    session.trust_env = False  # avoid broken proxy settings for local/server env

    last_error = None
    for url in SOURCES:
        try:
            resp = session.get(url, timeout=30)
            resp.raise_for_status()
            text = resp.text.strip()
            if "<html" in text.lower() or len(text) < 20:
                continue
            return text
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            continue

    if last_error:
        raise RuntimeError(f"All sources failed. Last error: {last_error}")
    raise RuntimeError("All sources returned invalid/non-CSV payloads.")


def _value(row: dict[str, str], *candidates: str) -> str | None:
    lowered = {k.strip().lower(): v for k, v in row.items() if k}
    for key in candidates:
        if key.lower() in lowered:
            return lowered[key.lower()]
    return None


def transform_to_close_only(raw_csv: str) -> list[dict[str, str]]:
    rows = []
    reader = csv.DictReader(raw_csv.splitlines())
    for row in reader:
        close = _value(row, "close")
        date = _value(row, "date")
        if not close or close.lower() == "null":
            continue
        rows.append({"date": date or "", "close": close})
    return rows


def save(rows: list[dict[str, str]]) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=["date", "close"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    content = fetch_csv_from_sources()
    data = transform_to_close_only(content)
    if not data:
        preview = "\\n".join(content.splitlines()[:5])
        raise SystemExit(f"No valid rows downloaded. Preview:\\n{preview}")
    save(data)
    print(f"Saved {len(data)} rows to {OUTPUT} at {datetime.utcnow().isoformat()}Z")
