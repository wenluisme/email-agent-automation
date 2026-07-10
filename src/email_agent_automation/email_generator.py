from __future__ import annotations

import hashlib

from .models import AccountManager, Customer


TRIGGER_NAMES = {
    "checkout_unpaid": "Checkout started but unpaid",
    "trial_active": "Active trial follow-up",
    "trial_high_usage": "High trial usage follow-up",
    "resource_exhausted": "Resource exhausted follow-up",
    "paid_user_winback": "Paid user winback",
}


def classify_customer(customer: Customer) -> tuple[str, str] | None:
    row = customer.raw
    if row.get("has_unpaid_order"):
        return "checkout_unpaid", "Customer started checkout but has not paid yet"
    if row.get("trial_state") == "active" and float(row.get("consume_rate") or 0) >= 60:
        return "trial_high_usage", "Trial usage is high"
    if row.get("trial_state") == "active":
        return "trial_active", "Customer is currently testing the product"
    if float(row.get("consume_rate") or 0) >= 100:
        return "resource_exhausted", "Resources appear to be exhausted"
    if customer.source == "paid_user":
        return "paid_user_winback", "Paid customer has a winback signal"
    return None


def stable_variant(*parts: str, modulo: int = 2) -> int:
    seed = "|".join(parts)
    return int(hashlib.sha1(seed.encode("utf-8")).hexdigest(), 16) % modulo


def signature(manager: AccountManager) -> str:
    lines = [
        'If you do not want me to follow up again, just reply "not needed" and I will not bother you further.',
        "",
        manager.first_name,
        f"Email: {manager.email}",
    ]
    if manager.telegram:
        lines.append(f"Telegram: {manager.telegram}")
    if manager.whatsapp:
        lines.append(f"WhatsApp: {manager.whatsapp}")
    return "\n".join(lines)


def generate_email(customer: Customer, manager: AccountManager, trigger_key: str) -> tuple[str, str]:
    name = customer.username or "there"
    package = str(customer.raw.get("package_name") or "your current plan")
    business = str(customer.raw.get("business_scope") or "your use case")
    consume_rate = customer.raw.get("consume_rate")
    variant = stable_variant(customer.email, trigger_key)

    subject_pool = {
        "checkout_unpaid": [
            f"{name}, your selected plan is still pending",
            "Want me to help check the plan you selected?",
        ],
        "trial_active": [
            f"{name}, how is your trial going?",
            "Anything stuck with your trial setup?",
        ],
        "trial_high_usage": [
            f"{name}, your trial usage looks active",
            "Your trial seems to be moving quickly",
        ],
        "resource_exhausted": [
            f"{name}, your resources may be exhausted",
            "Need help restoring your account resources?",
        ],
        "paid_user_winback": [
            f"{name}, checking whether we can still help your project",
            "If your project is still active, I can help reassess the setup",
        ],
    }

    opener = [
        f"Hi {name},\n\nI am {manager.first_name}. I took a quick look at your account status and wanted to check in.",
        f"Hi {name},\n\nI am {manager.first_name}. I noticed a small account-related item on your side and wanted to see if I can help.",
    ][variant]

    body_pool = {
        "checkout_unpaid": (
            f"{opener}\n\nYou previously selected {package}, but it looks like the payment has not been completed yet. "
            f"If you are still comparing plans, payment options, or setup details, I can help you check it quickly.\n\n"
            f"If useful, reply with target regions, use case, and approximate volume. For {business}, the right setup can make a meaningful difference."
        ),
        "trial_active": (
            f"{opener}\n\nYou are currently trying {package}. I wanted to check whether coverage, speed, and stability are meeting expectations.\n\n"
            "If you already know your target site type or countries, send me a short note and I can check whether the current setup fits."
        ),
        "trial_high_usage": (
            f"{opener}\n\nYour trial usage is around {consume_rate}%, so the test seems to be moving quickly. "
            "To avoid running out of resources later, it may be worth planning the paid package early.\n\n"
            "Send me expected daily usage and target regions, and I can suggest a stable option."
        ),
        "resource_exhausted": (
            f"{opener}\n\nYour {package} resources may be exhausted. If the project is still active, you may need renewal or a better-fit package.\n\n"
            "I can help check whether renewing the same plan or upgrading makes more sense."
        ),
        "paid_user_winback": (
            f"{opener}\n\nYou used the product before, but there has not been much recent activity. "
            "I wanted to check whether the project ended, or whether setup, cost, or performance caused the pause.\n\n"
            "If the project is still active, I can help reassess whether there is a better setup now."
        ),
    }

    return subject_pool[trigger_key][variant], body_pool[trigger_key] + "\n\n" + signature(manager)
