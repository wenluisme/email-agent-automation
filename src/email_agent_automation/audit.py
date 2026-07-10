from __future__ import annotations

import re

from .models import AuditResult, EmailCandidate

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PLACEHOLDER_RE = re.compile(r"\{\{|\}\}|\[[A-Z_]+\]")


def audit_candidates(
    candidates: list[EmailCandidate],
    suppressed_emails: set[str],
    recent_emails: set[str],
) -> AuditResult:
    issues: list[str] = []
    seen: set[str] = set()
    body_hashes: set[str] = set()

    for index, candidate in enumerate(candidates, start=1):
        email = candidate.customer.email.strip().lower()
        text = candidate.subject + "\n" + candidate.body_text

        if not EMAIL_RE.match(email):
            issues.append(f"#{index} invalid email: {email}")
        if email in seen:
            issues.append(f"#{index} duplicate email: {email}")
        seen.add(email)
        if email in suppressed_emails:
            issues.append(f"#{index} suppressed email included: {email}")
        if email in recent_emails:
            issues.append(f"#{index} recent email included: {email}")
        if not candidate.manager.email:
            issues.append(f"#{index} missing account manager sender: {email}")
        if PLACEHOLDER_RE.search(text):
            issues.append(f"#{index} placeholder found: {email}")
        if candidate.body_hash in body_hashes:
            issues.append(f"#{index} duplicate body hash: {email}")
        body_hashes.add(candidate.body_hash)

    return AuditResult(ok=not issues, issues=issues)
