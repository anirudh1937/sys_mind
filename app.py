"""
SysMind — Personal AI Assistant (24/7 desktop PA with tray + floating bot).
"""

from __future__ import annotations

import os
import sys
import threading
import time

import customtkinter as ctk

from collectors import metrics
from engine import anomaly, reminder
from engine.ollama_keeper import ensure_ollama_running, start_ollama_keeper_background, warmup_model
from engine.ollama_health import check_ollama_ready
from storage import db
from ui.bot_widget import FloatingBot
from ui.components import TerminalHeader
from ui.tab_dashboard import DashboardTab
from ui.theme import apply_bloomberg_theme, style_root, style_tabview
from engine.bootstrap import run_full_bootstrap
from engine.growth_coach import start_industry_news_background
from engine.weekly_digest import start_weekly_digest_background
from ui.tab_growth import GrowthTab
from ui.tab_history import HistoryTab
from ui.tab_pa import PATab
from ui.tab_reminders import RemindersTab
from ui.tab_storage import StorageTab
from engine.single_instance import acquire_single_instance, notify_already_running, release_single_instance
from ui.theme import BB
from ui.tray_icon import start_tray

_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def _metrics_writer_loop() -> None:
    try:
        db.insert_metric(metrics.collect_metrics())
    except Exception:
        pass
    while True:
        try:
            time.sleep(5.0)
            db.insert_metric(metrics.collect_metrics())
        except Exception:
            pass


class SysMindApp:
    def __init__(self) -> None:
        apply_bloomberg_theme()

        self.root = ctk.CTk()
        self.root.title("SYSMIND TERMINAL")
        self.root.geometry("1280x800")
        style_root(self.root)
        self._quitting = False

        self._header = TerminalHeader(self.root)
        self._header.pack(fill="x", side="top")

        self.tabs = ctk.CTkTabview(self.root, corner_radius=0)
        self.tabs.pack(fill="both", expand=True, padx=0, pady=0)
        style_tabview(self.tabs)
        for name in ("MONITOR", "GROWTH", "STORAGE", "ALERTS", "PA", "CHARTS"):
            self.tabs.add(name)
            try:
                self.tabs.tab(name).configure(fg_color=BB.BG)
            except Exception:
                pass

        self.growth_tab = GrowthTab(self.tabs.tab("GROWTH"))
        self.growth_tab.pack(fill="both", expand=True)
        self.pa_tab = PATab(self.tabs.tab("PA"))
        self.pa_tab.pack(fill="both", expand=True)
        DashboardTab(self.tabs.tab("MONITOR")).pack(fill="both", expand=True)
        StorageTab(self.tabs.tab("STORAGE")).pack(fill="both", expand=True)
        RemindersTab(self.tabs.tab("ALERTS")).pack(fill="both", expand=True)
        HistoryTab(self.tabs.tab("CHARTS")).pack(fill="both", expand=True)

        self.root.protocol("WM_DELETE_WINDOW", self._hide_to_tray)
        self.root.bind("<Unmap>", self._on_unmap)

        self.bot: FloatingBot | None = None
        try:
            self.bot = FloatingBot(
                self.root,
                on_open=self.show_window,
                on_hide=self._hide_bot,
                on_growth=self.open_growth_tab,
                on_tab=self.open_tab,
                on_quit=self.quit_app,
                get_pa_fn=self.get_pa_instance,
            )
        except Exception as e:
            import traceback
            print("Error initializing FloatingBot:")
            traceback.print_exc()

    def get_pa_instance(self):
        try:
            return self.pa_tab._ensure_pa()
        except Exception:
            return None

        start_tray(
            on_show=self.show_window,
            on_open_pa=self.open_pa_chat,
            on_quit=self.quit_app,
            on_growth=self.open_growth_tab,
        )

        self._start_background_services()
        self.root.after(1500, self._startup_sequence)

    def _start_background_services(self) -> None:
        try:
            anomaly.start_anomaly_detector_background()
        except Exception:
            pass
        try:
            reminder.start_reminder_scheduler_background()
        except Exception:
            pass
        try:
            threading.Thread(target=_metrics_writer_loop, name="metrics-writer", daemon=True).start()
        except Exception:
            pass
        try:
            start_ollama_keeper_background(on_status=self._on_ollama_status)
        except Exception:
            pass
        try:
            start_industry_news_background(on_new=self._on_new_ai_news, interval_hours=4.0)
        except Exception:
            pass
        try:
            start_weekly_digest_background(interval_days=7.0)
        except Exception:
            pass

    def _on_ollama_status(self, ok: bool, _msg: str) -> None:
        try:
            if self.bot:
                self.root.after(0, lambda: self.bot.set_pa_ready(ok))
        except Exception:
            pass

    def _on_new_ai_news(self, count: int, headline: str) -> None:
        try:
            from engine import notifier

            notifier.send_notification(
                "SysMind — AI industry",
                f"{count} new update(s). {headline[:120]}",
            )
            self.root.after(0, lambda: self.growth_tab.apply_news_headline(headline))
        except Exception:
            pass

    def _startup_sequence(self) -> None:
        def work() -> None:
            try:
                report = run_full_bootstrap()
                try:
                    self.root.after(0, lambda: self.growth_tab.apply_news_headline("Bootstrap complete"))
                except Exception:
                    pass
            except Exception:
                report = ""
            try:
                ensure_ollama_running()
                warmup_model()
                ok, msg = check_ollama_ready()
                if ok:
                    try:
                        self.pa_tab._ensure_pa()
                    except Exception:
                        pass
                from engine import notifier

                if ok:
                    notifier.send_notification("SysMind", "PA is online and ready.")
                else:
                    notifier.send_notification("SysMind", msg[:180])
                self._on_ollama_status(ok, msg)
            except Exception:
                pass

        threading.Thread(target=work, name="startup-pa", daemon=True).start()

    def _hide_to_tray(self) -> None:
        if self._quitting:
            try:
                self.root.destroy()
            except Exception:
                pass
            return
        try:
            self.root.withdraw()
            if self.bot:
                self.bot.deiconify()
                self.bot.lift()
                self.bot.attributes("-topmost", True)
            from engine import notifier

            notifier.send_notification("SysMind", "Still running as the SM bot and in the tray.")
        except Exception:
            pass

    def _on_unmap(self, event: object) -> None:
        try:
            if str(event.widget) == str(self.root) and self.root.state() == "iconic":
                self.root.after(100, self.root.withdraw)
                if self.bot:
                    self.root.after(120, lambda: (self.bot.deiconify(), self.bot.lift(), self.bot.attributes("-topmost", True)))
        except Exception:
            pass

    def _hide_bot(self) -> None:
        try:
            if self.bot:
                self.bot.withdraw()
        except Exception:
            pass

    def show_window(self) -> None:
        try:
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
        except Exception:
            pass

    def open_pa_chat(self) -> None:
        try:
            self.open_tab("PA")
            self.pa_tab._entry.focus_set()
        except Exception:
            pass

    def open_growth_tab(self) -> None:
        self.open_tab("GROWTH")

    def quit_app(self) -> None:
        self._quitting = True
        try:
            if self.bot:
                self.bot.destroy()
        except Exception:
            pass
        try:
            release_single_instance()
        except Exception:
            pass
        try:
            self.root.quit()
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)

    def open_tab(self, name: str) -> None:
        try:
            self.show_window()
            self.tabs.set(name)
            self._header.set_ticker(f"{name}  |  SYSMIND TERMINAL")
        except Exception:
            pass

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    if not acquire_single_instance():
        notify_already_running()
        sys.exit(0)

    app = SysMindApp()
    app.run()


if __name__ == "__main__":
    main()
