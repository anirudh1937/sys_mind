"""SQLite persistence for PA chat messages."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from typing import Any

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DB_PATH = os.path.join(_PROJECT_ROOT, "chat_history.db")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init_db() -> None:
    try:
        with _conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS chat (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL
                )
                """
            )
    except Exception:
        pass


_init_db()


def save_message(role: str, message: str) -> None:
    try:
        ts = datetime.now(timezone.utc).isoformat()
        with _conn() as c:
            c.execute(
                "INSERT INTO chat (timestamp, role, message) VALUES (?, ?, ?)",
                (ts, str(role), str(message)),
            )
    except Exception:
        pass


def get_messages_for_memory(limit: int = 10) -> list[dict[str, Any]]:
    """Recent chronological messages for LangChain memory hydration."""
    return get_recent_messages(limit=limit)


def get_recent_messages(limit: int = 50) -> list[dict[str, Any]]:
    try:
        lim = max(1, int(limit))
        with _conn() as c:
            cur = c.execute(
                """
                SELECT id, timestamp, role, message
                FROM chat
                ORDER BY id DESC
                LIMIT ?
                """,
                (lim,),
            )
            rows = [dict(row) for row in cur.fetchall()]
            rows.reverse()
            return rows
    except Exception:
        return []
