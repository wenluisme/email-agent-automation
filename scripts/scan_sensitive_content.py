from __future__ import annotations

import re
import sys
from pathlib import Path


EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}")
ALLOW_EMAIL_DOMAINS = {"example.com"}


def load_blocklist(root: Path) -> list[str]:
    terms_path = root / ".sensitive_terms"
    if not terms_path.exists():
        return []
    return [
        line.strip()
        for line in terms_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    blocklist = load_blocklist(root)
    issues: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path == Path(__file__).resolve():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        lowered = text.lower()
        for word in blocklist:
            if word.lower() in lowered:
                issues.append(f"{path.relative_to(root)} contains blocked term: {word}")
        for match in EMAIL_RE.findall(text):
            domain = match.split("@", 1)[1].lower()
            if domain not in ALLOW_EMAIL_DOMAINS:
                issues.append(f"{path.relative_to(root)} contains non-example email: {match}")
    if issues:
        print("\n".join(issues))
        return 1
    print("No sensitive content found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
