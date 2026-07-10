# AI Account Manager Email Automation

A privacy-first framework for sending personalized account-manager emails from customer lifecycle signals.

This project is a sanitized open-source template. It does not include any private customer data, production API endpoints, secrets, email tokens, or company-specific campaign logs.

## What It Does

- Pulls customer candidates from a configurable data source
- Classifies lifecycle triggers into email types
- Filters invalid emails, suppression-list users, and recently contacted users
- Generates personalized but non-identical account-manager email copy
- Audits every send batch before delivery
- Supports per-account daily limits
- Supports parallel sending queues for multiple account managers
- Keeps structured send logs for compliance and troubleshooting

## Typical Use Cases

- Signup but unpaid follow-up
- Checkout started but unpaid follow-up
- Trial active, interrupted, expiring, or high-usage follow-up
- First purchase onboarding follow-up
- Resource exhausted or renewal follow-up
- Dormant paid user winback

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp config.example.json config.json
python -m email_agent_automation.run_campaign --config config.json --dry-run
```

The default example uses local sample JSON and the console sender, so it will not send real emails.

## Send For Real

Implement a sender under `src/email_agent_automation/senders/`, or adapt the included console sender.

For production, always enable:

- Suppression list filtering
- Recent-send frequency control
- Pre-send audit
- Per-account sending limits
- Slow pacing per account
- Send logs

## Project Layout

```text
src/email_agent_automation/
  api_client.py          # Data source adapters
  audit.py               # Pre-send checks
  campaign.py            # Candidate selection and orchestration
  config.py              # Config loader
  email_generator.py     # Personalized copy generation
  models.py              # Shared dataclasses
  rate_limit.py          # Recent-send frequency control
  suppression.py         # Do-not-contact list
  run_campaign.py        # CLI entry point
  senders/
    base.py              # Sender interface
    console.py           # Safe demo sender
examples/
  sample_customers.json
  sample_suppression_list.csv
docs/
  api_contract.md
  data_fields.md
  safety_rules.md
```

## Safety Notes

Do not commit:

- Real API domains or secrets
- Customer emails, UIDs, orders, usage metrics, or logs
- OAuth tokens
- Suppression lists from real customers
- Production message bodies that reveal private business logic

Use `config.example.json` and fake data as the public reference.

## License

MIT
