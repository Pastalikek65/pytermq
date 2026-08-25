import pathlib

def test_worker_runs_pending(tmp_path):
    from pytermq.store import Store
    from pytermq.worker import run_once
    db = str(tmp_path / "q.db")
    s = Store(db)
    s.push("echo hello")
    rc = run_once(db)
    assert rc == 0
    assert s.list(status="done")[0].cmd == "echo hello"

def test_worker_failed_retry(tmp_path):
    from pytermq.store import Store
    from pytermq.worker import run_once
    db = str(tmp_path / "q.db")
    s = Store(db)
    s.push("false")
    rc = run_once(db)
    assert rc != 0
    j = s.list(status="failed")[0]
    assert j.retries == 1
    # second run should retry failed (retries<3)
    rc2 = run_once(db)
    # should have retried same job again, retries 2
    j2 = s.get(j.id)
    assert j2.retries == 2

def test_worker_log(tmp_path):
    from pytermq.store import Store
    from pytermq.worker import run_once
    db = str(tmp_path / "q.db")
    s = Store(db)
    s.push("echo logtest")
    run_once(db)
    j = s.list(status="done")[0]
    assert pathlib.Path(j.log_path).exists()
    assert "logtest" in pathlib.Path(j.log_path).read_text()
