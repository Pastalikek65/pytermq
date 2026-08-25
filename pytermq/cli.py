import argparse, os, pathlib

def default_db():
    xdg = os.environ.get("XDG_CACHE_HOME")
    if xdg:
        return str(pathlib.Path(xdg) / "pytermq" / "queue.db")
    home = pathlib.Path.home()
    return str(home / ".cache" / "pytermq" / "queue.db")

def main():
    p = argparse.ArgumentParser(prog="pytermq", description="Termux job queue — SQLite WAL")
    sub = p.add_subparsers(dest="cmd", required=True)
    a_push = sub.add_parser("push", help="push command")
    a_push.add_argument("command", nargs=argparse.REMAINDER, help="shell command to run")
    a_push.add_argument("--db", default=None)

    a_list = sub.add_parser("list", help="list jobs")
    a_list.add_argument("--status", default=None)
    a_list.add_argument("--db", default=None)

    a_log = sub.add_parser("log", help="show log")
    a_log.add_argument("id", type=int)
    a_log.add_argument("--db", default=None)

    a_retry = sub.add_parser("retry", help="retry failed job")
    a_retry.add_argument("id", type=int)
    a_retry.add_argument("--db", default=None)

    a_worker = sub.add_parser("worker", help="run one pending job")
    a_worker.add_argument("--once", action="store_true")
    a_worker.add_argument("--webhook", default=os.environ.get("PYTERMQ_WEBHOOK"))
    a_worker.add_argument("--db", default=None)

    args = p.parse_args()
    db = args.db or default_db()

    from .store import Store
    from .worker import run_once, run_job

    if args.cmd == "push":
        cmd = " ".join(args.command).strip()
        if not cmd:
            p.error("push requires command")
        s = Store(db)
        jid = s.push(cmd)
        print(jid)

    elif args.cmd == "list":
        s = Store(db)
        for j in s.list(status=args.status):
            print(f"{j.id}\t{j.status}\t{str(j.retries)}\t{j.cmd[:60]}")

    elif args.cmd == "log":
        s = Store(db)
        j = s.get(args.id)
        if j.log_path and pathlib.Path(j.log_path).exists():
            print(pathlib.Path(j.log_path).read_text())
        else:
            print(f"no log for {args.id} status={j.status}")

    elif args.cmd == "retry":
        s = Store(db)
        s.set_status(args.id, "pending")
        print(f"retried {args.id}")

    elif args.cmd == "worker":
        if args.once:
            res = run_once(db, webhook=args.webhook)
            if res is None:
                print("no pending jobs")
            else:
                print(f"ran job exit={res}")
        else:
            # simple loop
            import time
            while True:
                res = run_once(db, webhook=args.webhook)
                if res is None:
                    time.sleep(2)
                else:
                    print(f"ran {res}")
