from __future__ import annotations

from email_agent_automation.models import AccountManager, EmailCandidate


class ConsoleSender:
    """Safe demo sender that prints messages instead of sending real email."""

    def verify(self, manager: AccountManager) -> None:
        print(f"sender_ready manager={manager.owner_id} from={manager.email}")

    def send(self, candidate: EmailCandidate) -> None:
        print(
            "console_send "
            f"from={candidate.manager.email} "
            f"to={candidate.customer.email} "
            f"trigger={candidate.trigger_key} "
            f"subject={candidate.subject!r}"
        )
