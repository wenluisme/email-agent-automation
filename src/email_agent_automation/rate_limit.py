from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path


def load_recently_sent(path: str | Path, window_days: int) -> set[str]:
    history_path = Path(path)
    if not history_path.exists():
        return set()

    cutoff = datetime.now().astimezone() - timedelta(days=window_days)
    recent: set[str] = set()
    with history_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = (row.get("email") or "").strip().lower()
            sent_at = row.get("sent_at") or ""
            if not email or not sent_at:
                continue
            try:
                dt = datetime.fromisoformat(sent_at)
            except ValueError:
                continue
            if dt.tzinfo is None:
                dt = dt.astimezone()
            if dt >= cutoff:
                recent.add(email)
    return recent
