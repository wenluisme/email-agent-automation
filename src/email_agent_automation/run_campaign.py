from __future__ import annotations

import argparse

from .campaign import run_campaign
from .config import load_config


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.example.json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    dry_run = True if args.dry_run else False if args.send else None
    run_dir = run_campaign(config, dry_run=dry_run)
    print(f"run_dir={run_dir}")


if __name__ == "__main__":
    main()
