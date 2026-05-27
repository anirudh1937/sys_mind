"""Reusable Bloomberg-style UI components."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import customtkinter as ctk

from ui.theme import BB, Fonts, style_button, style_frame, style_label


class TerminalHeader(ctk.CTkFrame):
    """Top bar: branding, clock, status ticker."""

    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG_PANEL, corner_radius=0, height=48, **kwargs)
        self.pack_propagate(False)

        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", padx=12, pady=6)
        ctk.CTkLabel(left, text="SYSMIND", font=Fonts.DISPLAY, text_color=BB.ORANGE).pack(side="left")
        ctk.CTkLabel(left, text="  TERMINAL", font=Fonts.HEADLINE, text_color=BB.GRAY).pack(
            side="left", padx=(8, 0)
        )
        ctk.CTkLabel(left, text="  |  AI SYSTEMS MONITOR", font=Fonts.LABEL_SM, text_color=BB.GRAY_DIM).pack(
            side="left", padx=(12, 0)
        )

        self._clock = ctk.CTkLabel(self, text="", font=Fonts.MONO, text_color=BB.CYAN)
        self._clock.pack(side="right", padx=16, pady=8)

        self._ticker = ctk.CTkLabel(
            self,
            text="LIVE  •  LOCAL PA  •  OLLAMA  •  PORTFOLIO COACH  •  AGENT CONTROL",
            font=Fonts.TICKER,
            text_color=BB.AMBER,
        )
        self._ticker.pack(side="right", padx=8)
        self._tick_clock()

    def _tick_clock(self) -> None:
        try:
            self._clock.configure(text=datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))
            self.after(1000, self._tick_clock)
        except Exception:
            pass

    def set_ticker(self, text: str) -> None:
        try:
            self._ticker.configure(text=text[:120])
        except Exception:
            pass


class SectionBar(ctk.CTkFrame):
    """Orange section divider like Bloomberg panels."""

    def __init__(self, master: Any, title: str, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.ORANGE, height=22, corner_radius=0, **kwargs)
        self.pack_propagate(False)
        ctk.CTkLabel(
            self, text=f"  {title.upper()}  ", font=Fonts.LABEL, text_color=BB.BG, anchor="w"
        ).pack(side="left", fill="y", padx=2)


class MetricCard(ctk.CTkFrame):
    """Single KPI tile."""

    def __init__(self, master: Any, code: str, title: str, **kwargs: Any) -> None:
        super().__init__(
            master, fg_color=BB.BG_CARD, border_color=BB.BORDER, border_width=1, corner_radius=0, **kwargs
        )
        style_label(ctk.CTkLabel(self, text=code, anchor="w"), dim=True).pack(
            anchor="w", padx=10, pady=(8, 0)
        )
        style_label(ctk.CTkLabel(self, text=title, anchor="w"), dim=True).pack(anchor="w", padx=10)
        self._value = ctk.CTkLabel(self, text="—", anchor="w")
        style_label(self._value, value=True).pack(anchor="w", padx=10, pady=(4, 2))
        self._sub = ctk.CTkLabel(self, text="", anchor="w")
        style_label(self._sub, dim=True).pack(anchor="w", padx=10, pady=(0, 8))
        self._bar = ctk.CTkProgressBar(self, height=6)
        self._bar.pack(fill="x", padx=10, pady=(0, 10))
        from ui.theme import style_progress

        style_progress(self._bar)

    def update(self, value: str, sub: str = "", pct: float | None = None) -> None:
        try:
            self._value.configure(text=value)
            self._sub.configure(text=sub)
            if pct is not None:
                from ui.theme import metric_color, style_progress

                self._bar.set(min(1.0, max(0.0, pct / 100.0)))
                style_progress(self._bar, color=metric_color(pct))
        except Exception:
            pass


def terminal_button(parent: Any, text: str, command: Any, *, primary: bool = False) -> ctk.CTkButton:
    btn = ctk.CTkButton(parent, text=text.upper(), command=command, height=28)
    return style_button(btn, primary=primary)


def panel(parent: Any, **kwargs: Any) -> ctk.CTkFrame:
    f = ctk.CTkFrame(parent, corner_radius=0, **kwargs)
    return style_frame(f, card=True)
