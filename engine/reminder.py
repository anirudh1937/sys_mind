"""Simple JSON-backed reminders and periodic due checks."""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from datetime import datetime
from typing import Any

import schedule

from engine import notifier

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_REMINDERS_PATH = os.path.join(_PROJECT_ROOT, "reminders.json")
_lock = threading.Lock()


def _default_reminders() -> list[dict[str, Any]]:
    return []


def load_reminders() -> list[dict[str, Any]]:
    try:
        if not os.path.isfile(_REMINDERS_PATH):
            return _default_reminders()
        with open(_REMINDERS_PATH, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
        return _default_reminders()
    except Exception:
        return _default_reminders()


def _save_all(items: list[dict[str, Any]]) -> None:
    try:
        with open(_REMINDERS_PATH, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2)
    except Exception:
        pass


def save_reminder(title: str, datetime_str: str) -> dict[str, Any] | None:
    try:
        item = {
            "id": str(uuid.uuid4()),
            "title": str(title),
            "datetime": str(datetime_str),
            "done": False,
        }
        with _lock:
            items = load_reminders()
            items.append(item)
            _save_all(items)
        return item
    except Exception:
        return None


def delete_reminder(rem_id: str) -> None:
    try:
        with _lock:
            items = [r for r in load_reminders() if str(r.get("id")) != str(rem_id)]
            _save_all(items)
    except Exception:
        pass


def check_reminders() -> None:
    """Notify once when a reminder datetime is reached; mark as done."""
    try:
        now = datetime.now()
        with _lock:
            items = load_reminders()
            changed = False
            for r in items:
                if r.get("done"):
                    continue
                ds = str(r.get("datetime", "")).strip()
                if not ds:
                    continue
                try:
                    due = datetime.fromisoformat(ds)
                except ValueError:
                    try:
                        due = datetime.strptime(ds, "%Y-%m-%d %H:%M")
                    except ValueError:
                        continue
                if now >= due:
                    notifier.send_notification("SysMind reminder", str(r.get("title", "Reminder")))
                    r["done"] = True
                    changed = True
            if changed:
                _save_all(items)
    except Exception:
        pass


def start_reminder_scheduler_background() -> threading.Thread:
    """Run schedule loop on a daemon thread (check every ~60s)."""

    def job() -> None:
        try:
            check_reminders()
        except Exception:
            pass

    schedule.every(60).seconds.do(job)

    def loop() -> None:
        while True:
            try:
                schedule.run_pending()
            except Exception:
                pass
            time.sleep(1.0)

    t = threading.Thread(target=loop, name="reminder-scheduler", daemon=True)
    t.start()
    return t
