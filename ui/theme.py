"""
Bloomberg Terminal-inspired visual system for SysMind.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import customtkinter as ctk


@dataclass(frozen=True)
class BB:
    """Bloomberg palette."""

    BG = "#000000"
    BG_PANEL = "#0d0d0d"
    BG_CARD = "#141414"
    BG_INPUT = "#1c1c1c"
    BORDER = "#2a2a2a"
    BORDER_HI = "#404040"
    ORANGE = "#ff6600"
    ORANGE_DIM = "#cc5200"
    AMBER = "#ffaa00"
    WHITE = "#f0f0f0"
    GRAY = "#8a8a8a"
    GRAY_DIM = "#5c5c5c"
    GREEN = "#00c853"
    RED = "#ff1744"
    CYAN = "#00e5ff"
    BLUE = "#4a9eff"
    CHART_BG = "#0a0a0a"
    CHART_GRID = "#333333"
    CHART_LINE = "#ff6600"
    CHART_LINE2 = "#00e5ff"
    CHART_LINE3 = "#ffaa00"


class Fonts:
    DISPLAY = ("Consolas", 22, "bold")
    HEADLINE = ("Consolas", 14, "bold")
    MONO = ("Consolas", 12)
    MONO_SM = ("Consolas", 11)
    MONO_LG = ("Consolas", 28, "bold")
    LABEL = ("Segoe UI", 10, "bold")
    LABEL_SM = ("Segoe UI", 9)
    TICKER = ("Consolas", 10)


def apply_bloomberg_theme() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")


def style_root(root: ctk.CTk) -> None:
    try:
        root.configure(fg_color=BB.BG)
    except Exception:
        pass


def style_tabview(tv: ctk.CTkTabview) -> None:
    try:
        tv.configure(
            fg_color=BB.BG_PANEL,
            border_color=BB.BORDER,
            border_width=1,
            segmented_button_fg_color=BB.BG_CARD,
            segmented_button_selected_color=BB.ORANGE,
            segmented_button_selected_hover_color=BB.AMBER,
            segmented_button_unselected_color=BB.BG_CARD,
            segmented_button_unselected_hover_color=BB.BG_INPUT,
            text_color=BB.GRAY,
        )
    except Exception:
        pass


def style_frame(frame: ctk.CTkFrame, *, card: bool = False) -> ctk.CTkFrame:
    try:
        frame.configure(
            fg_color=BB.BG_CARD if card else BB.BG_PANEL,
            border_color=BB.BORDER,
            border_width=1,
            corner_radius=0,
        )
    except Exception:
        pass
    return frame


def style_button(btn: ctk.CTkButton, *, primary: bool = False, danger: bool = False) -> ctk.CTkButton:
    try:
        if danger:
            btn.configure(
                fg_color=BB.RED,
                hover_color="#d50032",
                text_color=BB.WHITE,
                corner_radius=0,
                font=Fonts.LABEL,
                border_width=1,
                border_color=BB.BORDER_HI,
            )
        elif primary:
            btn.configure(
                fg_color=BB.ORANGE,
                hover_color=BB.AMBER,
                text_color=BB.BG,
                corner_radius=0,
                font=Fonts.LABEL,
                border_width=1,
                border_color=BB.ORANGE_DIM,
            )
        else:
            btn.configure(
                fg_color=BB.BG_INPUT,
                hover_color=BB.BORDER_HI,
                text_color=BB.ORANGE,
                corner_radius=0,
                font=Fonts.LABEL,
                border_width=1,
                border_color=BB.BORDER,
            )
    except Exception:
        pass
    return btn


def style_entry(entry: ctk.CTkEntry) -> ctk.CTkEntry:
    try:
        entry.configure(
            fg_color=BB.BG_INPUT,
            border_color=BB.BORDER_HI,
            text_color=BB.WHITE,
            placeholder_text_color=BB.GRAY_DIM,
            corner_radius=0,
            font=Fonts.MONO,
            border_width=1,
        )
    except Exception:
        pass
    return entry


def style_textbox(tb: ctk.CTkTextbox) -> ctk.CTkTextbox:
    try:
        tb.configure(
            fg_color=BB.BG,
            border_color=BB.BORDER,
            text_color=BB.WHITE,
            corner_radius=0,
            font=Fonts.MONO,
            border_width=1,
        )
    except Exception:
        pass
    return tb


def style_progress(bar: ctk.CTkProgressBar, *, color: str | None = None) -> ctk.CTkProgressBar:
    try:
        bar.configure(
            fg_color=BB.BG_INPUT,
            progress_color=color or BB.ORANGE,
            corner_radius=0,
            height=8,
            border_width=0,
        )
    except Exception:
        pass
    return bar


def style_scrollable(sf: ctk.CTkScrollableFrame, *, label: str = "") -> ctk.CTkScrollableFrame:
    try:
        sf.configure(
            fg_color=BB.BG,
            border_color=BB.BORDER,
            label_text=label,
            label_fg_color=BB.ORANGE,
            label_text_color=BB.BG,
            label_font=Fonts.LABEL,
            corner_radius=0,
        )
    except Exception:
        pass
    return sf


def style_label(
    lbl: ctk.CTkLabel,
    *,
    headline: bool = False,
    dim: bool = False,
    accent: bool = False,
    value: bool = False,
) -> ctk.CTkLabel:
    try:
        if headline:
            lbl.configure(text_color=BB.ORANGE, font=Fonts.HEADLINE)
        elif value:
            lbl.configure(text_color=BB.WHITE, font=Fonts.MONO_LG)
        elif accent:
            lbl.configure(text_color=BB.CYAN, font=Fonts.MONO)
        elif dim:
            lbl.configure(text_color=BB.GRAY, font=Fonts.LABEL_SM)
        else:
            lbl.configure(text_color=BB.WHITE, font=Fonts.MONO)
    except Exception:
        pass
    return lbl


def metric_color(pct: float, *, invert: bool = False) -> str:
    """Green when healthy, red when stressed."""
    if invert:
        pct = 100 - pct
    if pct >= 85:
        return BB.RED
    if pct >= 70:
        return BB.AMBER
    return BB.GREEN


def configure_matplotlib_bloomberg(fig: Any, axes: list) -> None:
    try:
        fig.patch.set_facecolor(BB.CHART_BG)
        for ax in axes:
            ax.set_facecolor(BB.CHART_BG)
            ax.tick_params(colors=BB.GRAY, labelsize=8)
            ax.title.set_color(BB.ORANGE)
            ax.title.set_fontsize(10)
            ax.title.set_fontfamily("Consolas")
            for spine in ax.spines.values():
                spine.set_color(BB.BORDER)
            ax.grid(True, color=BB.CHART_GRID, alpha=0.6, linewidth=0.5)
    except Exception:
        pass
