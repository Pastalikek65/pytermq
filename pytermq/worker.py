import subprocess, pathlib, os, time
from .store import Store

def run_job(store_path: str, job_id: int, webhook: str | None = None):
    store = Store(store_path)
    job = store.get(job_id)
    store.set_status(job_id, "running")
    log_path = pathlib.Path(store_path).parent / f"job_{job_id}.log"
    try:
        # use proot if available? for now just shell
        result = subprocess.run(job.cmd, shell=True, capture_output=True, text=True, timeout=3600)
        log_path.write_text(result.stdout + "\n" + result.stderr)
        store.conn.execute("UPDATE jobs SET log_path=? WHERE id=?", (str(log_path), job_id))
        if result.returncode == 0:
            store.set_status(job_id, "done")
        else:
            store.set_status(job_id, "failed", increment_retries=True)
            if webhook:
                notify(webhook, f"pytermq job {job_id} failed: {job.cmd[:60]} (retry {job.retries+1})")
        return result.returncode
    except Exception as e:
        log_path.write_text(str(e))
        store.set_status(job_id, "failed", increment_retries=True)
        if webhook:
            notify(webhook, f"pytermq job {job_id} error: {e}")
        return 1

def notify(webhook: str, msg: str):
    try:
        import requests
        if webhook.startswith("http"):
            requests.post(webhook, json={"text": msg}, timeout=5)
        # ntfy: https://ntfy.sh/topic
        # telegram: https://api.telegram.org/bot<token>/sendMessage?chat_id=<id>&text=...
    except Exception:
        pass

def run_once(store_path: str, webhook: str | None = None):
    store = Store(store_path)
    pending = store.list(status="pending")
    if not pending:
        # also retry failed with retries <3
        failed = [j for j in store.list(status="failed") if j.retries < 3]
        if failed:
            pending = failed[:1]
    if not pending:
        return None
    job = pending[0]
    return run_job(store_path, job.id, webhook=webhook)
