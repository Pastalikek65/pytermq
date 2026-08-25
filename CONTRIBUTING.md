# Contributing to pytermq

```bash
git clone https://github.com/Pastalikek65/pytermq.git
cd pytermq
pip install -e ".[dev]"  # or pip install pytest requests
pytest -q                # 7 tests <0.4s
pytermq push "echo hi" && pytermq worker --once && pytermq list
```

- TDD: failing test first, minimal fix, keep `pytest` green.
- Keep it phone-friendly: no daemon, `sqlite` only, <50 lines per function.

PRs: fork → `feat/<name>` → `pytest -q` → update `README`/`CHANGELOG` → open PR.
