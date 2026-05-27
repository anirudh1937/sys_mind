"""SQLite persistence for time-series metrics."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DB_PATH = os.path.join(_PROJECT_ROOT, "metrics.db")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init_db() -> None:
    try:
        with _conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    cpu_percent REAL,
                    ram_percent REAL,
                    disk_percent REAL,
                    net_sent REAL,
                    net_recv REAL
                )
                """
            )
    except Exception:
        pass


_init_db()


def insert_metric(data_dict: dict[str, Any]) -> None:
    """Insert one metrics row. Expects keys aligned with collectors.metrics."""
    try:
        ts = datetime.now(timezone.utc).isoformat()
        with _conn() as c:
            c.execute(
                """
                INSERT INTO metrics (timestamp, cpu_percent, ram_percent, disk_percent, net_sent, net_recv)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    ts,
                    float(data_dict.get("cpu_percent", 0) or 0),
                    float(data_dict.get("ram_percent", 0) or 0),
                    float(data_dict.get("disk_percent_used", 0) or 0),
                    float(data_dict.get("net_bytes_sent_per_sec", 0) or 0),
                    float(data_dict.get("net_bytes_recv_per_sec", 0) or 0),
                ),
            )
    except Exception:
        pass


def get_metrics_last_n_hours(hours: float) -> list[dict[str, Any]]:
    """Return metric rows from the last `hours` hours as dicts."""
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=float(hours))
        cutoff_s = cutoff.isoformat()
        with _conn() as c:
            cur = c.execute(
                """
                SELECT id, timestamp, cpu_percent, ram_percent, disk_percent, net_sent, net_recv
                FROM metrics
                WHERE timestamp >= ?
                ORDER BY timestamp ASC
                """,
                (cutoff_s,),
            )
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []
