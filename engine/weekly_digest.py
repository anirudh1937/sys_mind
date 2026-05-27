"""Weekly AI growth digest notification."""

from __future__ import annotations

import json
import os
import threading
import time
from datetime import datetime, timezone
from typing import Any

from engine import notifier
from engine.project_advisor import format_recommendations, recommend_projects
from engine.system_profile import format_profile_text, build_system_profile
from storage.industry_news import fetch_and_store_news, format_news_digest

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_STATE_PATH = os.path.join(_PROJECT_ROOT, "data", "digest_state.json")


def _load_state() -> dict[str, Any]:
    try:
        if os.path.isfile(_STATE_PATH):
            with open(_STATE_PATH, encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _save_state(state: dict[str, Any]) -> None:
    try:
        os.makedirs(os.path.dirname(_STATE_PATH), exist_ok=True)
        with open(_STATE_PATH, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass


def build_weekly_digest() -> str:
    try:
        fetch_and_store_news()
    except Exception:
        pass
    profile = format_profile_text(build_system_profile())
    news = format_news_digest(6)
    projects = format_recommendations(recommend_projects(limit=3))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return (
        f"SYSMIND WEEKLY AI DIGEST — {now}\n"
        f"{'=' * 40}\n\n"
        f"LAPTOP STATUS:\n{profile}\n\n"
        f"INDUSTRY:\n{news}\n\n"
        f"FOCUS THIS WEEK:\n{projects}\n\n"
        "Tip: Ship one portfolio milestone this week (README + demo)."
    )


def send_weekly_digest() -> str:
    body = build_weekly_digest()
    try:
        notifier.send_notification("SysMind Weekly Digest", body[:200])
    except Exception:
        pass
    state = _load_state()
    state["last_digest"] = datetime.now(timezone.utc).isoformat()
    _save_state(state)
    return body


def start_weekly_digest_background(interval_days: float = 7.0) -> threading.Thread:
    def loop() -> None:
        while True:
            try:
                state = _load_state()
                last = state.get("last_digest")
                due = True
                if last:
                    try:
                        t0 = datetime.fromisoformat(last.replace("Z", "+00:00"))
                        if t0.tzinfo is None:
                            t0 = t0.replace(tzinfo=timezone.utc)
                        age_days = (datetime.now(timezone.utc) - t0).total_seconds() / 86400
                        due = age_days >= interval_days
                    except Exception:
                        pass
                if due:
                    send_weekly_digest()
            except Exception:
                pass
            time.sleep(3600.0)

    t = threading.Thread(target=loop, name="weekly-digest", daemon=True)
    t.start()
    return t
