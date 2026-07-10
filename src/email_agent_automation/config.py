from __future__ import annotations

from pathlib import Path
from typing import Any

from .models import AccountManager


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path)
    if config_path.suffix.lower() == ".json":
        import json

        data = json.loads(config_path.read_text(encoding="utf-8"))
    else:
        try:
            import yaml  # type: ignore
        except ModuleNotFoundError as exc:
            raise ModuleNotFoundError("Install PyYAML to use YAML config files, or use config.example.json.") from exc
        with config_path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    data["_config_dir"] = str(config_path.parent.resolve())
    return data


def resolve_path(config: dict[str, Any], value: str | Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return Path(config["_config_dir"]) / path


def load_managers(config: dict[str, Any]) -> dict[str, AccountManager]:
    managers: dict[str, AccountManager] = {}
    for owner_id, item in (config.get("account_managers") or {}).items():
        managers[owner_id] = AccountManager(
            owner_id=owner_id,
            display_name=str(item.get("display_name") or ""),
            email=str(item.get("email") or ""),
            telegram=str(item.get("telegram") or ""),
            whatsapp=str(item.get("whatsapp") or ""),
        )
    return managers
