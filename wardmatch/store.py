"""The review desk's memory: order lines, what was decided, and by whom. One SQLite file."""

import json
import os
import sqlite3
import threading
from pathlib import Path

DB = Path(os.environ.get("WARDMATCH_DB", "var/wardmatch.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS lines (
  id INTEGER PRIMARY KEY,
  text TEXT NOT NULL,
  state TEXT NOT NULL DEFAULT 'waiting',  -- waiting, matched, open, approved, rejected
  result TEXT,                            -- the proposal as JSON
  article TEXT,                           -- the approved article
  packs INTEGER,
  created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  decided TEXT
)"""


# The file on the disk is the memory. If the program stops, no decision is lost.
class Store:
    def __init__(self, path=DB):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.Lock()  # the web page and the worker share the connection
        self.run(SCHEMA)

    def run(self, sql, *values):
        with self.lock, self.db:
            return [dict(r) for r in self.db.execute(sql, values).fetchall()]

    def add(self, texts):
        for text in texts:
            self.run("INSERT INTO lines (text) VALUES (?)", text)

    def next_waiting(self):
        rows = self.run("SELECT * FROM lines WHERE state = 'waiting' ORDER BY id LIMIT 1")
        return rows[0] if rows else None

    # The program can only propose. It has no way to write "approved".
    def propose(self, line_id, ready, result):
        self.run(
            "UPDATE lines SET state = ?, result = ? WHERE id = ? AND state = 'waiting'",
            "matched" if ready else "open",
            json.dumps(result, ensure_ascii=False),
            line_id,
        )

    def decide(self, line_id, article, packs):
        """A person has decided. Without an article, the line is rejected."""
        self.run(
            "UPDATE lines SET state = ?, article = ?, packs = ?, decided = CURRENT_TIMESTAMP"
            " WHERE id = ? AND state != 'waiting'",
            "approved" if article else "rejected",
            article,
            packs,
            line_id,
        )

    def all(self):
        rows = self.run("SELECT * FROM lines ORDER BY id")
        return [r | {"result": json.loads(r["result"]) if r["result"] else None} for r in rows]

    def clear(self):
        self.run("DELETE FROM lines")
