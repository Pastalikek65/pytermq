# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

Do not open a public issue. Use GitHub private advisory: https://github.com/Pastalikek65/pytermq/security/advisories/new

We respond within 48h, fix critical within 14 days.

## Notes

- `pytermq` runs shell commands via `shell=True` — only push trusted commands. Do not push untrusted user input.
- Webhook URLs (`PYTERMQ_WEBHOOK`, `--webhook`) are sent via `requests` without logging — keep them secret.
- Cache at `~/.cache/pytermq/queue.db` stores `cmd` in plain text (`0700` dir).
