"""Bloomberg-style reminders."""

from __future__ import annotations

from typing import Any

import customtkinter as ctk

from engine import reminder
from ui.components import SectionBar, terminal_button
from ui.theme import BB, Fonts, style_entry, style_scrollable


class RemindersTab(ctk.CTkFrame):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG, corner_radius=0, **kwargs)

        SectionBar(self, "ALERTS & REMINDERS").pack(fill="x")

        form = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, border_color=BB.BORDER, border_width=1, corner_radius=0)
        form.pack(fill="x", padx=8, pady=8)
        ctk.CTkLabel(form, text="TITLE", font=Fonts.LABEL, text_color=BB.ORANGE).grid(
            row=0, column=0, padx=12, pady=8, sticky="w"
        )
        self._title = style_entry(ctk.CTkEntry(form, placeholder_text="Alert title"))
        self._title.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        ctk.CTkLabel(form, text="DATETIME", font=Fonts.LABEL, text_color=BB.ORANGE).grid(
            row=1, column=0, padx=12, pady=8, sticky="w"
        )
        self._when = style_entry(ctk.CTkEntry(form, placeholder_text="2026-12-25 18:00"))
        self._when.grid(row=1, column=1, padx=8, pady=8, sticky="ew")
        form.grid_columnconfigure(1, weight=1)
        terminal_button(form, "ADD ALERT", self._add, primary=True).grid(row=2, column=1, padx=8, pady=8, sticky="e")

        self._list = style_scrollable(ctk.CTkScrollableFrame(self), label="SCHEDULED ALERTS")
        self._list.pack(fill="both", expand=True, padx=8, pady=8)
        self._reload()

    def _reload(self) -> None:
        try:
            for w in self._list.winfo_children():
                w.destroy()
            for r in reminder.load_reminders():
                row = ctk.CTkFrame(self._list, fg_color=BB.BG_CARD, border_color=BB.BORDER, border_width=1)
                row.pack(fill="x", pady=2)
                rid = str(r.get("id", ""))
                title = str(r.get("title", ""))
                when = str(r.get("datetime", ""))
                done = bool(r.get("done"))
                col = BB.GRAY if done else BB.WHITE
                ctk.CTkLabel(
                    row,
                    text=f"{title}  |  {when}{'  [DONE]' if done else ''}",
                    font=Fonts.MONO,
                    text_color=col,
                    anchor="w",
                ).pack(side="left", fill="x", expand=True, padx=8, pady=6)
                terminal_button(row, "DEL", lambda i=rid: self._delete(i)).pack(side="right", padx=6, pady=4)
        except Exception:
            pass

    def _add(self) -> None:
        try:
            t, w = self._title.get().strip(), self._when.get().strip()
            if t and w:
                reminder.save_reminder(t, w)
                self._title.delete(0, "end")
                self._when.delete(0, "end")
                self._reload()
        except Exception:
            pass

    def _delete(self, rid: str) -> None:
        try:
            reminder.delete_reminder(rid)
            self._reload()
        except Exception:
            pass
