from __future__ import annotations

import csv
import hashlib
import json
import threading
import time
from datetime import datetime
from pathlib import Path

from .api_client import LocalJsonCustomerSource
from .audit import audit_candidates
from .config import load_managers, resolve_path
from .email_generator import TRIGGER_NAMES, classify_customer, generate_email
from .models import EmailCandidate
from .rate_limit import load_recently_sent
from .senders.console import ConsoleSender
from .suppression import load_suppression_list


def build_candidates(config: dict) -> tuple[list[EmailCandidate], set[str], set[str]]:
    managers = load_managers(config)
    data_source = config.get("data_source") or {}
    if data_source.get("type") != "local_json":
        raise ValueError("Only local_json is implemented in the open-source template.")

    source = LocalJsonCustomerSource(resolve_path(config, data_source["path"]))
    customers = source.fetch_customers()
    suppressed = load_suppression_list(resolve_path(config, config["suppression"]["path"]))
    recent = load_recently_sent(
        resolve_path(config, config["send_history"]["path"]),
        int(config["campaign"].get("recent_send_window_days", 7)),
    )

    limit = int(config["campaign"].get("per_account_daily_limit", 50))
    per_owner_counts: dict[str, int] = {}
    candidates: list[EmailCandidate] = []

    for customer in customers:
        email = customer.email.strip().lower()
        if not email or email in suppressed or email in recent:
            continue
        manager = managers.get(customer.owner_id)
        if manager is None:
            continue
        count = per_owner_counts.get(customer.owner_id, 0)
        if count >= limit:
            continue
        classification = classify_customer(customer)
        if not classification:
            continue
        trigger_key, reason = classification
        subject, body = generate_email(customer, manager, trigger_key)
        candidates.append(
            EmailCandidate(
                customer=customer,
                manager=manager,
                trigger_key=trigger_key,
                trigger_name=TRIGGER_NAMES[trigger_key],
                reason=reason,
                subject=subject,
                body_text=body,
                body_hash=hashlib.sha256(body.encode("utf-8")).hexdigest(),
            )
        )
        per_owner_counts[customer.owner_id] = count + 1

    return candidates, suppressed, recent


def write_manifest(run_dir: Path, candidates: list[EmailCandidate], audit_issues: list[str]) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest = [
        {
            "uid": c.customer.uid,
            "email": c.customer.email,
            "owner_id": c.customer.owner_id,
            "manager_email": c.manager.email,
            "trigger_key": c.trigger_key,
            "trigger_name": c.trigger_name,
            "reason": c.reason,
            "subject": c.subject,
            "body_text": c.body_text,
            "body_hash": c.body_hash,
        }
        for c in candidates
    ]
    (run_dir / "send_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (run_dir / "pre_send_audit.json").write_text(
        json.dumps({"ok": not audit_issues, "issues": audit_issues}, indent=2),
        encoding="utf-8",
    )


def send_candidates(config: dict, run_dir: Path, candidates: list[EmailCandidate]) -> None:
    sender = ConsoleSender()
    interval = int(config["campaign"].get("interval_seconds_per_account", 120))
    parallel = bool(config["campaign"].get("parallel_accounts", True))
    log_path = run_dir / "send_log.csv"
    lock = threading.Lock()

    grouped: dict[str, list[EmailCandidate]] = {}
    for candidate in candidates:
        grouped.setdefault(candidate.customer.owner_id, []).append(candidate)

    def send_queue(items: list[EmailCandidate]) -> None:
        if not items:
            return
        sender.verify(items[0].manager)
        for index, candidate in enumerate(items, start=1):
            sender.send(candidate)
            with lock:
                with log_path.open("a", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(
                        f,
                        fieldnames=["sent_at", "email", "owner_id", "manager_email", "trigger_key", "subject", "status"],
                    )
                    writer.writerow(
                        {
                            "sent_at": datetime.now().astimezone().replace(microsecond=0).isoformat(),
                            "email": candidate.customer.email,
                            "owner_id": candidate.customer.owner_id,
                            "manager_email": candidate.manager.email,
                            "trigger_key": candidate.trigger_key,
                            "subject": candidate.subject,
                            "status": "sent",
                        }
                    )
            if index < len(items):
                time.sleep(interval)

    with log_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["sent_at", "email", "owner_id", "manager_email", "trigger_key", "subject", "status"],
        )
        writer.writeheader()

    if parallel:
        threads = [threading.Thread(target=send_queue, args=(items,)) for items in grouped.values()]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    else:
        for items in grouped.values():
            send_queue(items)


def run_campaign(config: dict, dry_run: bool | None = None) -> Path:
    output_dir = resolve_path(config, config["campaign"].get("output_dir", "runs"))
    run_dir = output_dir / datetime.now().strftime("%Y%m%d_%H%M%S")
    candidates, suppressed, recent = build_candidates(config)
    audit = audit_candidates(candidates, suppressed, recent)
    write_manifest(run_dir, candidates, audit.issues)
    if not audit.ok:
        raise RuntimeError(f"Pre-send audit failed: {audit.issues}")
    effective_dry_run = bool(config["campaign"].get("dry_run", True)) if dry_run is None else dry_run
    if not effective_dry_run:
        send_candidates(config, run_dir, candidates)
    return run_dir
