"""SQLite-backed share storage for fragnode."""
from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS shares (
    fragment_id TEXT PRIMARY KEY,
    share_data BLOB NOT NULL,
    integrity_hash TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    accessed_at TEXT,
    access_count INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_shares_created ON shares(created_at DESC);

CREATE TABLE IF NOT EXISTS access_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fragment_id TEXT NOT NULL,
    operation TEXT NOT NULL,         -- store | retrieve | delete
    actor TEXT,                      -- bearer-token hash or mTLS CN later
    ts TEXT NOT NULL,
    success INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_access_ts ON access_log(ts DESC);
"""


class ShareStorage:
    """Thread-safe-ish SQLite store for fragment shares.

    For our PoC throughput (a few req/s) SQLite with WAL mode is more than sufficient.
    """

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, isolation_level=None)
        try:
            yield conn
        finally:
            conn.close()

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat()

    @staticmethod
    def _hash(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    def store(self, fragment_id: str, share_data: bytes, actor: str | None = None) -> dict:
        h = self._hash(share_data)
        ts = self._now()
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO shares "
                "(fragment_id, share_data, integrity_hash, size_bytes, created_at, accessed_at, access_count) "
                "VALUES (?, ?, ?, ?, ?, NULL, 0)",
                (fragment_id, share_data, h, len(share_data), ts),
            )
            self._log(conn, fragment_id, "store", actor, success=True)
        return {"fragment_id": fragment_id, "integrity_hash": h, "size_bytes": len(share_data), "stored_at": ts}

    def retrieve(self, fragment_id: str, actor: str | None = None) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT share_data, integrity_hash, size_bytes, created_at FROM shares WHERE fragment_id = ?",
                (fragment_id,),
            ).fetchone()
            if row is None:
                self._log(conn, fragment_id, "retrieve", actor, success=False)
                return None
            ts = self._now()
            conn.execute(
                "UPDATE shares SET accessed_at = ?, access_count = access_count + 1 WHERE fragment_id = ?",
                (ts, fragment_id),
            )
            self._log(conn, fragment_id, "retrieve", actor, success=True)
            return {
                "fragment_id": fragment_id,
                "share_data": row[0],
                "integrity_hash": row[1],
                "size_bytes": row[2],
                "stored_at": row[3],
            }

    def delete(self, fragment_id: str, actor: str | None = None) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM shares WHERE fragment_id = ?", (fragment_id,))
            success = cur.rowcount > 0
            self._log(conn, fragment_id, "delete", actor, success=success)
            return success

    def stats(self) -> dict:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*), COALESCE(SUM(size_bytes), 0), COALESCE(SUM(access_count), 0) FROM shares"
            ).fetchone()
            return {"total_shares": row[0], "total_bytes": row[1], "total_accesses": row[2]}

    def _log(self, conn: sqlite3.Connection, fragment_id: str, op: str, actor: str | None, success: bool) -> None:
        conn.execute(
            "INSERT INTO access_log (fragment_id, operation, actor, ts, success) VALUES (?, ?, ?, ?, ?)",
            (fragment_id, op, actor, self._now(), 1 if success else 0),
        )
