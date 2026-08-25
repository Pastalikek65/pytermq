# Changelog

All notable changes to `pytermq` will be documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-08-25
### Added
- SQLite WAL `jobs(id, cmd, status, retries, created_at, updated_at, log_path)` at `~/.cache/pytermq/queue.db` (`0700`, `XDG_CACHE_HOME` support)
- `push` `list --status` `log <id>` `retry <id>` `worker --once` / loop + `--webhook` (ntfy/Telegram via `requests`)
- `subprocess.run(shell=True)` 1h timeout, `job_<id>.log` per job, failed retry up to 3
- 7 tests (store 4 + worker 3) `pytest` <0.4s, `store` WAL + `worker` log/retry
