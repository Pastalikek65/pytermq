import sqlite3
import pathlib
from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass
class Job:
    id: int
    cmd: str
    status: str
    retries: int
    created_at: str
    updated_at: str
    log_path: str = ""

class Store:
    def __init__(self, path: str):
        self.path = str(path)
        pathlib.Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cmd TEXT NOT NULL,
            status TEXT NOT NULL,
            retries INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            log_path TEXT
        )
        """)

    def push(self, cmd: str) -> int:
        now = datetime.now(timezone.utc).isoformat()
        cur = self.conn.execute("INSERT INTO jobs(cmd,status,retries,created_at,updated_at) VALUES(?,?,?,?,?)",
                                (cmd, "pending", 0, now, now))
        return cur.lastrowid

    def get(self, jid: int) -> Job:
        cur = self.conn.execute("SELECT id,cmd,status,retries,created_at,updated_at,log_path FROM jobs WHERE id=?", (jid,))
        row = cur.fetchone()
        if not row:
            raise KeyError(jid)
        return Job(*row)

    def list(self, status=None):
        if status:
            cur = self.conn.execute("SELECT id,cmd,status,retries,created_at,updated_at,log_path FROM jobs WHERE status=? ORDER BY id", (status,))
        else:
            cur = self.conn.execute("SELECT id,cmd,status,retries,created_at,updated_at,log_path FROM jobs ORDER BY id")
        return [Job(*r) for r in cur.fetchall()]

    def set_status(self, jid: int, status: str, increment_retries=False):
        now = datetime.now(timezone.utc).isoformat()
        if increment_retries:
            self.conn.execute("UPDATE jobs SET status=?, updated_at=?, retries=retries+1 WHERE id=?", (status, now, jid))
        else:
            self.conn.execute("UPDATE jobs SET status=?, updated_at=? WHERE id=?", (status, now, jid))

    def close(self):
        self.conn.close()
