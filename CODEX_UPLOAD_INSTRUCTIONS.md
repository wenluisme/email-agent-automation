# Instructions For Codex On Another Computer

Your task is to publish this folder as a new GitHub repository.

## Critical Privacy Rule

Only upload the files inside this extracted `email-agent-automation` folder.

Do not search, copy, commit, or upload any parent directory, Downloads folder, customer files, private CRM folders, browser data, token files, logs, or local configuration files.

This package is intentionally sanitized. It should contain only generic framework code, fake example data, and public documentation.

## Before Uploading

Run these checks from the extracted folder:

```bash
python3 scripts/scan_sensitive_content.py
PYTHONPATH=src python3 -m email_agent_automation.run_campaign --config config.example.json --dry-run
```

Expected results:

- Sensitive scan prints `No sensitive content found.`
- Dry run prints a `run_dir=...` path

After the dry run, remove the generated `runs/` folder before committing:

```bash
rm -rf runs
```

## Create And Push Repository

Recommended repository name:

```text
email-agent-automation
```

Recommended description:

```text
Privacy-first account-manager email automation framework with suppression lists, frequency control, audits, and parallel sender queues.
```

Commands:

```bash
git init
git add .
git commit -m "Initial open-source release"
gh repo create email-agent-automation --public --source=. --remote=origin --push
```

If GitHub CLI is not available, create an empty public repository on GitHub in the browser, then run:

```bash
git remote add origin https://github.com/<YOUR_USERNAME>/email-agent-automation.git
git branch -M main
git push -u origin main
```

## Do Not Add

- Real customer data
- Real suppression lists
- Real API URLs
- Real secret rules or tokens
- Real account-manager names, emails, phone numbers, Telegram, or WhatsApp
- Production send logs
- Any private company-specific files
