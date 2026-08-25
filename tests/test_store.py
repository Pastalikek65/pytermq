import tempfile, pathlib
import pytest

def test_push_and_list(tmp_path):
    from pytermq.store import Store
    db = tmp_path / "q.db"
    s = Store(str(db))
    id1 = s.push("echo hi")
    id2 = s.push("sleep 1 && false")
    assert id1 == 1
    assert id2 == 2
    jobs = s.list()
    assert len(jobs) == 2
    assert jobs[0].cmd == "echo hi"
    assert jobs[0].status == "pending"

def test_retry_increments(tmp_path):
    from pytermq.store import Store
    db = tmp_path / "q.db"
    s = Store(str(db))
    jid = s.push("false")
    s.set_status(jid, "failed", increment_retries=True)
    j = s.get(jid)
    assert j.retries == 1
    assert j.status == "failed"

def test_list_filter(tmp_path):
    from pytermq.store import Store
    db = tmp_path / "q.db"
    s = Store(str(db))
    s.push("echo a")
    jid = s.push("echo b")
    s.set_status(jid, "done")
    assert len(s.list(status="pending")) == 1
    assert len(s.list(status="done")) == 1

def test_persistence(tmp_path):
    from pytermq.store import Store
    db = tmp_path / "q.db"
    s = Store(str(db))
    s.push("echo hi")
    s2 = Store(str(db))
    assert len(s2.list()) == 1
