#!/usr/bin/env python3
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

import requests


STOOQ_URL = "https://stooq.com/q/d/l/?s=xauusd&i=d"
OUTPUT = Path("data/xauusd_real.csv")


def fetch_stooq_csv() -> str:
    resp = requests.get(STOOQ_URL, timeout=30)
    resp.raise_for_status()
    return resp.text


def transform_to_close_only(raw_csv: str) -> list[dict[str, str]]:
    rows = []
    reader = csv.DictReader(raw_csv.splitlines())
    for row in reader:
        close = row.get("Close")
        date = row.get("Date")
        if not close or close.lower() == "null":
            continue
        rows.append({"date": date, "close": close})
    return rows


def save(rows: list[dict[str, str]]) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=["date", "close"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    content = fetch_stooq_csv()
    data = transform_to_close_only(content)
    if not data:
        raise SystemExit("No valid rows downloaded.")
    save(data)
    print(f"Saved {len(data)} rows to {OUTPUT} at {datetime.utcnow().isoformat()}Z")
