"""Cache AI industry news from RSS feeds."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from typing import Any
from xml.etree import ElementTree

import requests

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DB_PATH = os.path.join(_PROJECT_ROOT, "ai_industry.db")

RSS_FEEDS = [
    ("Hugging Face", "https://huggingface.co/blog/feed.xml"),
    ("Google AI", "https://blog.google/technology/ai/rss/"),
    ("OpenAI", "https://openai.com/blog/rss.xml"),
    ("arXiv cs.AI", "http://export.arxiv.org/rss/cs.AI"),
    ("MIT Tech Review AI", "https://www.technologyreview.com/topic/artificial-intelligence/feed"),
]


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(_DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _init() -> None:
    try:
        with _conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS news (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fetched_at TEXT,
                    source TEXT,
                    title TEXT,
                    link TEXT UNIQUE,
                    summary TEXT,
                    published TEXT
                )
                """
            )
    except Exception:
        pass


_init()


def _parse_rss_xml(xml_text: str, source: str, limit: int = 8) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    try:
        root = ElementTree.fromstring(xml_text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        entries = root.findall(".//item") or root.findall(".//atom:entry", ns) or root.findall(".//entry")
        for ent in entries[:limit]:
            title = (ent.findtext("title") or ent.find("{http://www.w3.org/2005/Atom}title", default="") or "").strip()
            link = (ent.findtext("link") or "").strip()
            if not link:
                l2 = ent.find("{http://www.w3.org/2005/Atom}link", ns)
                if l2 is not None:
                    link = l2.get("href", "")
            summary = (ent.findtext("description") or ent.findtext("summary") or "")[:500]
            pub = ent.findtext("pubDate") or ent.findtext("published") or ""
            if title and link:
                items.append(
                    {
                        "source": source,
                        "title": title,
                        "link": link,
                        "summary": summary,
                        "published": pub,
                    }
                )
    except Exception:
        pass
    return items


def fetch_and_store_news() -> tuple[int, list[str]]:
    """Fetch RSS feeds; return (new_count, headlines for notifications)."""
    new_headlines: list[str] = []
    new_count = 0
    now = datetime.now(timezone.utc).isoformat()
    for source, url in RSS_FEEDS:
        try:
            r = requests.get(url, timeout=15, headers={"User-Agent": "SysMind/1.0"})
            if r.status_code != 200:
                continue
            for item in _parse_rss_xml(r.text, source, limit=6):
                try:
                    with _conn() as c:
                        c.execute(
                            """
                            INSERT OR IGNORE INTO news
                            (fetched_at, source, title, link, summary, published)
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            (
                                now,
                                item["source"],
                                item["title"],
                                item["link"],
                                item.get("summary", ""),
                                item.get("published", ""),
                            ),
                        )
                        if c.total_changes > 0:
                            new_count += 1
                            new_headlines.append(f"{source}: {item['title'][:80]}")
                except Exception:
                    continue
        except Exception:
            continue
    return new_count, new_headlines


def get_recent_news(limit: int = 20) -> list[dict[str, Any]]:
    try:
        with _conn() as c:
            cur = c.execute(
                """
                SELECT source, title, link, summary, published, fetched_at
                FROM news ORDER BY id DESC LIMIT ?
                """,
                (max(1, int(limit)),),
            )
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def format_news_digest(limit: int = 8) -> str:
    rows = get_recent_news(limit)
    if not rows:
        return "No AI news cached yet. Say 'refresh ai news' or wait for background update."
    lines = ["AI INDUSTRY UPDATES (latest):"]
    for r in rows:
        lines.append(f"• [{r.get('source')}] {r.get('title')}")
        if r.get("link"):
            lines.append(f"  {r.get('link')}")
    return "\n".join(lines)
