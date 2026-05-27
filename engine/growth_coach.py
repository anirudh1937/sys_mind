"""AI industry coach: news, projects, Stanford-range growth, system-aware guidance."""

from __future__ import annotations

import re
import threading
import time
from typing import Any

from engine.colab_links import list_colab_projects, open_colab_for_project
from engine.project_advisor import (
    format_recommendations,
    format_single_project_check,
    recommend_projects,
)
from engine.system_profile import build_system_profile, format_profile_text
from engine.upgrade_advisor import recommend_upgrades
from engine.weekly_digest import build_weekly_digest, send_weekly_digest
from storage.industry_news import fetch_and_store_news, format_news_digest

_STANFORD_PATH = """
STANFORD-RANGE GROWTH PLAN (continuous):
1. Foundations: Python, linear algebra, probability, ML (Andrew Ng / fast.ai style).
2. Build: 2 shipped repos with README, tests, and demo video (RAG + agents strong in 2025–2026).
3. Depth: 1 paper replication or novel eval (write clearly — blog + charts).
4. Signal: Kaggle/competition OR open-source contributions OR research-style report.
5. Network: public writeups, Hugging Face models/datasets, concise LinkedIn/GitHub.
Aim for top-5% portfolio depth, not volume — quality + reproducibility.
"""


def handle_coach_message(text: str) -> str | None:
    """Return coach response without LLM when message matches coach intents."""
    raw = (text or "").strip()
    low = raw.lower()

    if not raw:
        return None

    if low in ("/news", "/ai news", "ai news", "industry news", "ai trends", "refresh ai news"):
        try:
            n, _ = fetch_and_store_news()
            digest = format_news_digest(10)
            return f"Fetched {n} new items.\n\n{digest}"
        except Exception as e:
            return f"News fetch issue: {e!s}\n\n{format_news_digest(8)}"

    if re.search(r"\b(recommend|suggest)\b.*\bproject", low) or low in (
        "recommend projects",
        "project ideas",
        "portfolio projects",
        "stanford projects",
    ):
        tier = "stanford" if "stanford" in low else None
        projs = recommend_projects(tier=tier, limit=5)
        return format_recommendations(projs)

    if m := re.search(r"can i (?:run|do|build|work on)\s+(.+)", low):
        return format_single_project_check(m.group(1))

    if m := re.search(r"(?:compatible|fit|support).*(?:project|llm|model|finetune)\s+(.+)", low):
        return format_single_project_check(m.group(1))

    if low in ("my system", "system profile", "laptop specs", "can my laptop"):
        return format_profile_text(build_system_profile())

    if "stanford" in low and ("path" in low or "plan" in low or "grow" in low or "guide" in low):
        profile = format_profile_text(build_system_profile())
        projs = recommend_projects(limit=3)
        return f"{profile}\n\n{_STANFORD_PATH}\n\n{format_recommendations(projs)}"

    if "portfolio" in low or "career" in low or "grow" in low:
        news = format_news_digest(5)
        projs = format_recommendations(recommend_projects(limit=4))
        return f"{news}\n\n{projs}\n\n{_STANFORD_PATH}"

    if low in ("weekly digest", "week digest", "/digest", "my digest"):
        return send_weekly_digest()

    if "gpu upgrade" in low or "hardware upgrade" in low or "upgrade laptop" in low:
        return recommend_upgrades()

    if m := re.search(r"open colab\s+(.+)", low):
        return open_colab_for_project(m.group(1).strip())

    if low in ("colab links", "list colab", "cloud notebooks"):
        return list_colab_projects()

    if "update everything" in low or "bootstrap" in low or "health check" in low:
        from engine.bootstrap import run_full_bootstrap
        return run_full_bootstrap()

    return None


def build_coach_context_block() -> str:
    """Inject into PA system prompt."""
    try:
        profile = format_profile_text(build_system_profile())
        news = format_news_digest(5)
        top = format_recommendations(recommend_projects(limit=2))
        return (
            "\n\n--- AI GROWTH COACH (always guide toward Stanford-range excellence) ---\n"
            f"{profile}\n\n{news}\n\n{top}\n"
            "Coach commands: 'ai news', 'recommend projects', 'can I run <project>', "
            "'stanford path', 'my system'. You are the user's AI career mentor — cite real "
            "machine stats; push high-value projects even if they need cloud GPU later.\n"
        )
    except Exception:
        return ""


def start_industry_news_background(
    on_new: Any | None = None,
    interval_hours: float = 4.0,
) -> threading.Thread:
    def loop() -> None:
        while True:
            try:
                n, headlines = fetch_and_store_news()
                if n > 0 and on_new and headlines:
                    on_new(n, headlines[0])
            except Exception:
                pass
            time.sleep(max(3600.0, interval_hours * 3600.0))

    t = threading.Thread(target=loop, name="ai-news-watcher", daemon=True)
    t.start()
    return t
