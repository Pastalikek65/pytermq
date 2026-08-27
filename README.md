# pytermq

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Termux](https://img.shields.io/badge/Termux-friendly-brightgreen?logo=android)](https://termux.dev)

Ultra-light job queue for Termux — SQLite WAL, no daemon, 30MB RAM.

I built it because `cron` dies on Android and `termux-job-scheduler` is flaky. You push a shell command, a tiny worker runs it and retries on failure, and you get a Telegram/ntfy ping.

```bash
pipx install pytermq   # or pip install git+https://github.com/Pastalikek65/pytermq.git
pytermq push "python train.py --epochs 10"
pytermq list
pytermq worker --once              # run one pending job
pytermq worker                     # loop forever (for termux:boot)
pytermq log 1
pytermq retry 1
```

Single file `~/.cache/pytermq/queue.db` (or `$XDG_CACHE_HOME/pytermq/queue.db`), WAL, `0700`. Works offline, survives reboot.

![demo](https://raw.githubusercontent.com/Pastalikek65/pytermq/main/demo.gif)

## Why

Termux kills background jobs when you swipe away. `pytermq` keeps them in SQLite and lets you retry with one command. No Redis, no Docker, no systemd.

- **Push:** `pytermq push "rclone sync ..."` → pending
- **Worker:** `pytermq worker --once` → runs, writes `job_1.log`, marks `done` or `failed` + retry count
- **Retry:** failed jobs retry up to 3 times automatically on next `worker --once`
- **Notify:** `PYTERMQ_WEBHOOK=https://ntfy.sh/my-topic pytermq worker --once` or Telegram `https://api.telegram.org/bot<token>/sendMessage?chat_id=<id>&text=`

## Install (Termux)

```bash
pkg install python
pip install pytermq
# or
pipx install git+https://github.com/Pastalikek65/pytermq.git
```

## Usage

```bash
pytermq push "echo hi"
pytermq push "bash backup.sh"
pytermq list                 # pending
pytermq list --status failed
pytermq log 1
pytermq retry 1
pytermq worker --once --webhook https://ntfy.sh/my-topic
```

**Termux:Boot**

Put `~/.termux/boot/pytermq.sh`:

```bash
#!/data/data/com.termux/files/usr/bin/sh
pytermq worker &
```

## How it works

`store.py` → SQLite WAL `jobs(id, cmd, status, retries, created_at, updated_at, log_path)`.  
`worker.py` → `subprocess.run(shell=True)` with 1h timeout, writes `job_<id>.log`.  
`cli.py` → `argparse`, `XDG_CACHE_HOME` support.

No daemon. No CGO. Just `python -m pytermq`.

## Dev

```bash
pytest -q          # 7 tests <0.3s
pytermq push "echo test" && pytermq worker --once && pytermq list --status done
```

## License

MIT — built on a phone, tested on a phone.
