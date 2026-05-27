"""Bloomberg-style storage analytics."""

from __future__ import annotations

import threading
from typing import Any

import customtkinter as ctk

from collectors import app_storage
from ui.components import SectionBar, terminal_button
from ui.theme import BB, Fonts, style_progress


class StorageTab(ctk.CTkFrame):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG, corner_radius=0, **kwargs)
        self._rows: list[tuple[ctk.CTkLabel, ctk.CTkProgressBar, ctk.CTkLabel]] = []

        SectionBar(self, "STORAGE — PROGRAM FILES ANALYTICS").pack(fill="x")

        top = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, corner_radius=0)
        top.pack(fill="x", pady=4)
        self._status = ctk.CTkLabel(top, text="IDLE", font=Fonts.MONO, text_color=BB.GRAY)
        self._status.pack(side="left", padx=12, pady=8)
        terminal_button(top, "REFRESH SCAN", self._start_scan, primary=True).pack(side="right", padx=12, pady=6)

        hdr = ctk.CTkFrame(self, fg_color=BB.BG_CARD, corner_radius=0)
        hdr.pack(fill="x", padx=8, pady=(4, 0))
        ctk.CTkLabel(hdr, text="APPLICATION", font=Fonts.LABEL, text_color=BB.ORANGE, width=240, anchor="w").pack(
            side="left", padx=8, pady=4
        )
        ctk.CTkLabel(hdr, text="SIZE (GB)", font=Fonts.LABEL, text_color=BB.ORANGE, width=80, anchor="e").pack(
            side="right", padx=8, pady=4
        )

        self._list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=BB.BG,
            border_color=BB.BORDER,
            label_text="",
            corner_radius=0,
        )
        self._list_frame.pack(fill="both", expand=True, padx=8, pady=8)

        for _ in range(10):
            row = ctk.CTkFrame(self._list_frame, fg_color=BB.BG_CARD, border_color=BB.BORDER, border_width=1)
            row.pack(fill="x", pady=2)
            name_lbl = ctk.CTkLabel(row, text="—", width=220, anchor="w", font=Fonts.MONO, text_color=BB.WHITE)
            bar = style_progress(ctk.CTkProgressBar(row))
            sz_lbl = ctk.CTkLabel(row, text="—", width=72, anchor="e", font=Fonts.MONO, text_color=BB.CYAN)
            name_lbl.pack(side="left", padx=8, pady=6)
            bar.pack(side="left", fill="x", expand=True, padx=4, pady=6)
            sz_lbl.pack(side="right", padx=8)
            self._rows.append((name_lbl, bar, sz_lbl))

        self._start_scan()

    def _start_scan(self) -> None:
        self._status.configure(text="SCANNING…", text_color=BB.AMBER)

        def work() -> None:
            try:
                data = app_storage.scan_program_files_storage(15)
                top10 = data[:10]
                mx = max((r.get("size_gb", 0.0) or 0.0) for r in top10) or 1.0

                def apply() -> None:
                    for i, roww in enumerate(self._rows):
                        name_lbl, bar, sz_lbl = roww
                        if i < len(top10):
                            r = top10[i]
                            gb = float(r.get("size_gb", 0) or 0)
                            name_lbl.configure(text=str(r.get("app", ""))[:32])
                            sz_lbl.configure(text=f"{gb:.2f}")
                            bar.set(min(1.0, gb / mx))
                        else:
                            name_lbl.configure(text="")
                            sz_lbl.configure(text="")
                            bar.set(0)
                    self._status.configure(text="COMPLETE — TOP 10", text_color=BB.GREEN)

                self.after(0, apply)
            except Exception:
                self.after(0, lambda: self._status.configure(text="SCAN FAILED", text_color=BB.RED))

        threading.Thread(target=work, daemon=True).start()
