from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol

from .models import Customer


class CustomerSource(Protocol):
    def fetch_customers(self) -> list[Customer]:
        ...


class LocalJsonCustomerSource:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def fetch_customers(self) -> list[Customer]:
        rows = json.loads(self.path.read_text(encoding="utf-8"))
        customers: list[Customer] = []
        for row in rows:
            customers.append(
                Customer(
                    uid=str(row.get("uid") or ""),
                    email=str(row.get("email") or "").strip().lower(),
                    username=str(row.get("username") or ""),
                    owner_id=str(row.get("owner_id") or ""),
                    source=str(row.get("source") or ""),
                    raw=dict(row),
                )
            )
        return customers
