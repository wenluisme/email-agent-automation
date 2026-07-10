from __future__ import annotations

from typing import Protocol

from email_agent_automation.models import AccountManager, EmailCandidate


class EmailSender(Protocol):
    def verify(self, manager: AccountManager) -> None:
        ...

    def send(self, candidate: EmailCandidate) -> None:
        ...
