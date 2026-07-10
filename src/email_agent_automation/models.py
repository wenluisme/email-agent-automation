from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AccountManager:
    owner_id: str
    display_name: str
    email: str
    telegram: str = ""
    whatsapp: str = ""

    @property
    def first_name(self) -> str:
        return self.display_name.split()[0] if self.display_name else "there"


@dataclass(frozen=True)
class Customer:
    uid: str
    email: str
    username: str
    owner_id: str
    source: str
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EmailCandidate:
    customer: Customer
    manager: AccountManager
    trigger_key: str
    trigger_name: str
    reason: str
    subject: str
    body_text: str
    body_hash: str


@dataclass(frozen=True)
class AuditResult:
    ok: bool
    issues: list[str]
