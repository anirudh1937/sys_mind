"""Bloomberg-style confirmation dialog."""

from __future__ import annotations

import threading
from typing import Any

import customtkinter as ctk

from ui.components import terminal_button
from ui.theme import BB, Fonts, style_label


def ask_confirm(root: Any, description: str, *, title: str = "SYSMIND — EXECUTE ACTION") -> bool:
    result = {"ok": False}
    done = threading.Event()

    def show() -> None:
        try:
            dlg = ctk.CTkToplevel(root)
            dlg.title(title)
            dlg.geometry("480x240")
            dlg.configure(fg_color=BB.BG)
            dlg.attributes("-topmost", True)
            dlg.grab_set()

            hdr = ctk.CTkFrame(dlg, fg_color=BB.ORANGE, height=28, corner_radius=0)
            hdr.pack(fill="x")
            ctk.CTkLabel(hdr, text="  AGENT EXECUTION REQUEST", font=Fonts.LABEL, text_color=BB.BG).pack(
                side="left", pady=4
            )

            style_label(
                ctk.CTkLabel(dlg, text="Confirm system action:", font=Fonts.HEADLINE),
                headline=True,
            ).pack(padx=20, pady=(16, 8), anchor="w")
            style_label(
                ctk.CTkLabel(dlg, text=description, wraplength=440, justify="left", font=Fonts.MONO_SM),
            ).pack(padx=20, pady=8, anchor="w")

            row = ctk.CTkFrame(dlg, fg_color="transparent")
            row.pack(pady=20)

            def yes() -> None:
                result["ok"] = True
                dlg.destroy()
                done.set()

            def no() -> None:
                done.set()
                dlg.destroy()

            terminal_button(row, "ALLOW", yes, primary=True).pack(side="left", padx=10)
            b = ctk.CTkButton(row, text="DENY", command=no, width=100, height=28, corner_radius=0)
            b.configure(fg_color=BB.BG_INPUT, hover_color=BB.RED, text_color=BB.RED, font=Fonts.LABEL)
            b.pack(side="left", padx=10)
            dlg.protocol("WM_DELETE_WINDOW", no)
        except Exception:
            done.set()

    try:
        root.after(0, show)
        done.wait(timeout=300)
    except Exception:
        pass
    return bool(result["ok"])
