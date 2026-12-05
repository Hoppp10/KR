"""SQLite-журнал вычислений."""

from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any, List, Optional

DEFAULT_DB = Path("primrec_journal.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS computations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    function_name TEXT NOT NULL,
    args TEXT NOT NULL,
    result TEXT,
    trace TEXT,
    duration_ms REAL NOT NULL,
    created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_fn ON computations(function_name);
"""

class Journal:
    """Журнал вычислений на SQLite."""

    def __init__(self, db_path: str | Path = DEFAULT_DB):
        self.db_path = str(db_path)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    def log(
        self,
        function_name: str,
        args: tuple[Any, ...],
        result: Any,
        trace: Optional[dict] = None,
        duration_ms: float = 0.0,
    ) -> int:
        cur = self._conn.execute(
            "INSERT INTO computations(function_name, args, result, trace, duration_ms, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                function_name,
                json.dumps(list(args), ensure_ascii=False),
                json.dumps(result, ensure_ascii=False) if result is not None else None,
                json.dumps(trace, ensure_ascii=False) if trace is not None else None,
                duration_ms,
                time.time(),
            ),
        )
        self._conn.commit()
        return int(cur.lastrowid)

    def history(self, limit: int = 50) -> List[dict]:
        cur = self._conn.execute(
            "SELECT id, function_name, args, result, duration_ms, created_at "
            "FROM computations ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        rows = []
        for r in cur.fetchall():
            rows.append(
                {
                    "id": r[0],
                    "function_name": r[1],
                    "args": json.loads(r[2]),
                    "result": json.loads(r[3]) if r[3] is not None else None,
                    "duration_ms": r[4],
                    "created_at": r[5],
                }
            )
        return rows

    def get_trace(self, computation_id: int) -> Optional[dict]:
        cur = self._conn.execute("SELECT trace FROM computations WHERE id = ?", (computation_id,))
        row = cur.fetchone()
        if row is None or row[0] is None:
            return None
        return json.loads(row[0])

    def clear(self) -> None:
        self._conn.execute("DELETE FROM computations")
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()
