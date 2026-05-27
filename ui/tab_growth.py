"""Bloomberg-style AI Growth / industry terminal."""

from __future__ import annotations

import threading
from typing import Any

import customtkinter as ctk

from engine.bootstrap import run_full_bootstrap
from engine.colab_links import open_colab_for_project
from engine.growth_coach import _STANFORD_PATH, handle_coach_message
from engine.project_advisor import format_recommendations, recommend_projects
from engine.system_profile import build_system_profile, format_profile_text
from engine.upgrade_advisor import recommend_upgrades
from engine.weekly_digest import send_weekly_digest
from storage.industry_news import fetch_and_store_news, format_news_digest
from ui.components import SectionBar, terminal_button
from ui.theme import BB, Fonts, style_entry, style_label, style_textbox


class GrowthTab(ctk.CTkFrame):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG, corner_radius=0, **kwargs)

        SectionBar(self, "AI GROWTH — INDUSTRY & PORTFOLIO").pack(fill="x")

        bar = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, corner_radius=0)
        bar.pack(fill="x", padx=0, pady=4)
        for txt, cmd in [
            ("NEWS", self._refresh_news),
            ("PROJECTS", self._show_projects),
            ("SPECS", self._show_profile),
            ("DIGEST", self._weekly),
            ("GPU PLAN", self._upgrades),
            ("COLAB", self._open_top_colab),
            ("SYNC", self._bootstrap),
        ]:
            terminal_button(bar, txt, cmd).pack(side="left", padx=3, pady=6)
        self._status = ctk.CTkLabel(bar, text="READY", font=Fonts.MONO, text_color=BB.GREEN)
        self._status.pack(side="right", padx=12)

        self._text = style_textbox(ctk.CTkTextbox(self, wrap="word"))
        self._text.pack(fill="both", expand=True, padx=8, pady=4)

        ask = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, corner_radius=0)
        ask.pack(fill="x")
        ctk.CTkLabel(ask, text="QUERY>", font=Fonts.MONO, text_color=BB.ORANGE).pack(side="left", padx=12, pady=10)
        self._entry = style_entry(ctk.CTkEntry(ask, placeholder_text="ai news | recommend projects | stanford path"))
        self._entry.pack(side="left", fill="x", expand=True, padx=4, pady=8)
        terminal_button(ask, "RUN", self._ask, primary=True).pack(side="right", padx=12, pady=8)

        self._show_welcome()
        threading.Thread(target=self._refresh_news, daemon=True).start()

    def _set_text(self, content: str) -> None:
        try:
            self._text.delete("1.0", "end")
            self._text.insert("1.0", content)
        except Exception:
            pass

    def _show_welcome(self) -> None:
        self._set_text(
            "╔══════════════════════════════════════════════════════════╗\n"
            "║  SYSMIND AI GROWTH TERMINAL — STANFORD-RANGE TRACK       ║\n"
            "╚══════════════════════════════════════════════════════════╝\n\n"
            "FEEDS: Models • Research • Products • Portfolio fit • GPU roadmap\n\n"
            + _STANFORD_PATH
        )

    def _refresh_news(self) -> None:
        self._status.configure(text="FETCH…", text_color=BB.AMBER)

        def work() -> None:
            try:
                n, _ = fetch_and_store_news()
                msg = f"▸ MARKET WIRE (+{n} new)\n\n{format_news_digest(15)}"
            except Exception as e:
                msg = f"ERR: {e!s}\n\n{format_news_digest(10)}"

            self.after(0, lambda: (self._status.configure(text="READY", text_color=BB.GREEN), self._set_text(msg)))

        threading.Thread(target=work, daemon=True).start()

    def _show_projects(self) -> None:
        try:
            self._set_text(format_recommendations(recommend_projects(limit=6, include_stretch=True)))
        except Exception as e:
            self._set_text(str(e))

    def _show_profile(self) -> None:
        try:
            self._set_text(format_profile_text(build_system_profile()))
        except Exception as e:
            self._set_text(str(e))

    def _weekly(self) -> None:
        self._status.configure(text="DIGEST…", text_color=BB.AMBER)

        def work() -> None:
            try:
                t = send_weekly_digest()
            except Exception as e:
                t = str(e)
            self.after(0, lambda: (self._status.configure(text="READY", text_color=BB.GREEN), self._set_text(t)))

        threading.Thread(target=work, daemon=True).start()

    def _upgrades(self) -> None:
        try:
            self._set_text(recommend_upgrades())
        except Exception:
            pass

    def _open_top_colab(self) -> None:
        try:
            projs = recommend_projects(limit=5)
            cloud = [p for p in projs if p.get("fit", {}).get("verdict") in ("cloud_recommended", "upgrade_required")]
            target = (cloud[0] if cloud else projs[0]) if projs else None
            pid = str(target.get("id", "rag-production")) if target else "rag-production"
            self._set_text(open_colab_for_project(pid))
        except Exception as e:
            self._set_text(str(e))

    def _bootstrap(self) -> None:
        self._status.configure(text="SYNC…", text_color=BB.AMBER)

        def work() -> None:
            try:
                t = run_full_bootstrap()
            except Exception as e:
                t = str(e)
            self.after(0, lambda: (self._status.configure(text="READY", text_color=BB.GREEN), self._set_text(t)))

        threading.Thread(target=work, daemon=True).start()

    def _ask(self) -> None:
        q = self._entry.get().strip()
        if not q:
            return
        self._entry.delete(0, "end")
        self._status.configure(text="RUN…", text_color=BB.AMBER)

        def work() -> None:
            try:
                ans = handle_coach_message(q) or f"UNKNOWN CMD: {q}\nTry: ai news | recommend projects"
            except Exception as e:
                ans = str(e)
            self.after(0, lambda: (self._status.configure(text="READY", text_color=BB.GREEN), self._set_text(ans)))

        threading.Thread(target=work, daemon=True).start()

    def apply_news_headline(self, headline: str) -> None:
        try:
            self._text.insert("end", f"\n\n▸ BREAKING: {headline}")
        except Exception:
            pass
