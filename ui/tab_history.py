"""Bloomberg-style metrics charts."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from storage import db
from ui.components import SectionBar, terminal_button
from ui.theme import BB, Fonts, configure_matplotlib_bloomberg


class HistoryTab(ctk.CTkFrame):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG, corner_radius=0, **kwargs)
        self._hours = 1.0

        SectionBar(self, "HISTORICAL SERIES — SYSMETRICS").pack(fill="x")

        bar = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, corner_radius=0)
        bar.pack(fill="x", pady=4)
        ctk.CTkLabel(bar, text="RANGE:", font=Fonts.LABEL, text_color=BB.GRAY).pack(side="left", padx=12)
        for h, label in [(1, "1H"), (6, "6H"), (24, "24H")]:
            terminal_button(bar, label, lambda hh=h: self._set_range(hh)).pack(side="left", padx=3, pady=6)

        self._fig = Figure(figsize=(10, 6), dpi=100, facecolor=BB.CHART_BG)
        self._axes = [self._fig.add_subplot(311), self._fig.add_subplot(312), self._fig.add_subplot(313)]
        configure_matplotlib_bloomberg(self._fig, self._axes)
        self._fig.tight_layout(rect=[0, 0.02, 1, 0.96])

        self._canvas_frame = ctk.CTkFrame(self, fg_color=BB.BG_CARD, border_color=BB.BORDER, border_width=1)
        self._canvas_frame.pack(fill="both", expand=True, padx=8, pady=8)
        self._canvas = FigureCanvasTkAgg(self._fig, master=self._canvas_frame)
        self._canvas.get_tk_widget().configure(bg=BB.CHART_BG)
        self._canvas.get_tk_widget().pack(fill="both", expand=True)

        self._redraw()

    def _set_range(self, hours: float) -> None:
        try:
            self._hours = float(hours)
            self._redraw()
        except Exception:
            pass

    def _parse_ts(self, s: str) -> datetime | None:
        try:
            return datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None

    def _redraw(self) -> None:
        try:
            rows = db.get_metrics_last_n_hours(self._hours)
            xs: list[datetime] = []
            cpu, ram, dsk = [], [], []
            for r in rows:
                t = self._parse_ts(str(r.get("timestamp", "")))
                if t is None:
                    continue
                xs.append(t)
                cpu.append(float(r.get("cpu_percent", 0) or 0))
                ram.append(float(r.get("ram_percent", 0) or 0))
                dsk.append(float(r.get("disk_percent", 0) or 0))

            colors = [BB.CHART_LINE, BB.CHART_LINE2, BB.CHART_LINE3]
            for ax, title, ys, col in zip(
                self._axes,
                ["CPU %", "RAM %", "DISK C: %"],
                [cpu, ram, dsk],
                colors,
            ):
                ax.clear()
                ax.set_facecolor(BB.CHART_BG)
                if xs and ys:
                    ax.plot(xs, ys, color=col, linewidth=1.4)
                ax.set_title(title, color=BB.ORANGE, fontsize=10, fontfamily="Consolas")
                ax.tick_params(colors=BB.GRAY, labelsize=8)
                for spine in ax.spines.values():
                    spine.set_color(BB.BORDER)
                ax.grid(True, color=BB.CHART_GRID, alpha=0.5)
            self._fig.autofmt_xdate()
            self._canvas.draw_idle()
        except Exception:
            pass
