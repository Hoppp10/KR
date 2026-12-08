"""Тесты SQLite-журнала."""

import tempfile
from pathlib import Path

from storage.journal import Journal


def test_log_and_history():
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "j.db"
        j = Journal(db)
        jid = j.log("add", (2, 3), 5, {"label": "add", "value": 5}, 1.23)
        assert jid > 0
        items = j.history()
        assert len(items) == 1
        assert items[0]["function_name"] == "add"
        assert items[0]["result"] == 5
        tr = j.get_trace(jid)
        assert tr["value"] == 5
        j.clear()
        assert j.history() == []
        j.close()


def test_journal_persist():
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "j2.db"
        j1 = Journal(db)
        j1.log("factorial", (5,), 120)
        j1.close()
        j2 = Journal(db)
        items = j2.history()
        assert len(items) == 1
        assert items[0]["result"] == 120
        j2.close()