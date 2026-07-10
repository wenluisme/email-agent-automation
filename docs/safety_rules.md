# Safety Rules

This project is designed to be published without private business information.

## Never Commit

- Real customer emails, user IDs, names, phone numbers, addresses, or usage data
- Real suppression lists
- Production API domains or staging API domains
- Secret generation rules, API keys, OAuth tokens, cookies, or session files
- Real account-manager names, emails, Telegram handles, WhatsApp numbers, or signatures
- Production send logs, raw API responses, or campaign run folders
- Company-specific naming, private workflow notes, or internal field names

## Required Before Publishing

1. Use only fake example data.
2. Use only `example.com` emails.
3. Keep real configuration in `config.yaml`, which is ignored by Git.
4. Keep public configuration in `config.example.yaml`.
5. Run a sensitive-content scan before pushing.

## Recommended Operational Controls

- Honor suppression lists.
- Enforce recent-send frequency limits.
- Use per-sender daily caps.
- Send slowly per account.
- Audit every batch before sending.
- Stop immediately on sender authentication or delivery errors.
- Keep private send logs outside the public repository.
