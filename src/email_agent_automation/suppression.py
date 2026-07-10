from __future__ import annotations

import csv
from pathlib import Path


def load_suppression_list(path: str | Path) -> set[str]:
    file_path = Path(path)
    if not file_path.exists():
        return set()
    suppressed: set[str] = set()
    with file_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = (row.get("email") or "").strip().lower()
            if email:
                suppressed.add(email)
    return suppressed
