"""Bloomberg-style PA terminal chat."""

from __future__ import annotations

import threading
from typing import Any

import customtkinter as ctk

from engine.ai_pa import AIPA
from engine.ollama_health import check_ollama_ready
from storage import chat_history
from ui.components import SectionBar, terminal_button
from ui.confirm_dialog import ask_confirm
from ui.theme import BB, Fonts, style_entry, style_label, style_scrollable, style_textbox


class PATab(ctk.CTkFrame):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG, corner_radius=0, **kwargs)
        self._root = self.winfo_toplevel()
        self._agent_mode = ctk.BooleanVar(value=True)

        SectionBar(self, "PA TERMINAL — SYSMIND AI").pack(fill="x")

        top = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, height=36, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)
        self._status = ctk.CTkLabel(top, text="CONNECTING…", font=Fonts.MONO, text_color=BB.AMBER)
        self._status.pack(side="left", padx=12, pady=8)
        ctk.CTkSwitch(
            top,
            text="AGENT EXEC",
            variable=self._agent_mode,
            progress_color=BB.ORANGE,
            button_color=BB.GRAY,
            font=Fonts.LABEL_SM,
            text_color=BB.GRAY,
        ).pack(side="right", padx=12)

        style_label(
            ctk.CTkLabel(
                self,
                text="CMD: ai news | recommend projects | install pip X | stanford path",
                font=Fonts.TICKER,
            ),
            dim=True,
        ).pack(anchor="w", padx=12, pady=4)

        self._pa: AIPA | None = None
        self._thinking = ctk.CTkLabel(self, text="", font=Fonts.MONO, text_color=BB.ORANGE)
        self._thinking.pack(anchor="w", padx=12)

        self._scroll = style_scrollable(ctk.CTkScrollableFrame(self), label="SESSION LOG")
        self._scroll.pack(fill="both", expand=True, padx=8, pady=4)

        bottom = ctk.CTkFrame(self, fg_color=BB.BG_PANEL, corner_radius=0)
        bottom.pack(fill="x", padx=0, pady=0)
        ctk.CTkLabel(bottom, text="SYSMIND>", font=Fonts.MONO, text_color=BB.ORANGE).pack(
            side="left", padx=(12, 4), pady=10
        )
        self._entry = style_entry(
            ctk.CTkEntry(bottom, placeholder_text="Enter command or question…")
        )
        self._entry.pack(side="left", fill="x", expand=True, padx=4, pady=8)
        terminal_button(bottom, "SEND", self._send, primary=True).pack(side="right", padx=12, pady=8)
        self._entry.bind("<Return>", lambda _e: self._send())

        self._load_history()

    def _confirm_action(self, description: str) -> bool:
        try:
            return ask_confirm(self._root, description)
        except Exception:
            return False

    def _ensure_pa(self) -> AIPA | None:
        if self._pa is None:
            try:
                self._status.configure(text="LOADING OLLAMA / PHI3:MINI…", text_color=BB.AMBER)
                self._pa = AIPA()
                threading.Thread(target=self._check_ollama_status, daemon=True).start()
            except Exception as e:
                self._status.configure(text=f"INIT FAIL: {e!s}", text_color=BB.RED)
                return None
        return self._pa

    def _check_ollama_status(self) -> None:
        try:
            ok, msg = check_ollama_ready()
            color = BB.GREEN if ok else BB.AMBER
            short = "ONLINE" if ok else "OFFLINE"
            self.after(0, lambda: self._status.configure(text=f"PA {short}  |  {msg[:60]}", text_color=color))
        except Exception:
            pass

    def _append_line(self, prefix: str, text: str, color: str) -> None:
        try:
            row = ctk.CTkFrame(self._scroll, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=prefix, font=Fonts.MONO, text_color=color, width=90, anchor="w").pack(
                side="left", padx=(4, 0)
            )
            ctk.CTkLabel(
                row, text=text, font=Fonts.MONO_SM, text_color=BB.WHITE, anchor="w", justify="left"
            ).pack(side="left", fill="x", expand=True, padx=4)
        except Exception:
            pass

    def _append_bubble(self, role: str, text: str) -> None:
        if role == "user":
            self._append_line("USER", text, BB.CYAN)
        else:
            self._append_line("PA", text, BB.AMBER)

    def _load_history(self) -> None:
        try:
            for w in self._scroll.winfo_children():
                w.destroy()
            self._append_line("SYS", "Session log — Bloomberg PA Terminal", BB.GRAY)
            for row in chat_history.get_recent_messages(50):
                self._append_bubble(str(row.get("role", "")), str(row.get("message", "")))
        except Exception:
            pass

    def _send(self) -> None:
        try:
            msg = self._entry.get().strip()
            if not msg:
                return
            self._entry.delete(0, "end")
            self._append_bubble("user", msg)
            self._thinking.configure(text="PROCESSING…")
            agent_on = bool(self._agent_mode.get())
            confirm_fn = self._confirm_action if agent_on else None

            def work() -> None:
                try:
                    pa = self._ensure_pa()
                    if pa is None:
                        reply = "PA OFFLINE — free ~2GB RAM, start Ollama."
                    else:
                        reply = pa.chat(msg, confirm=confirm_fn, agent_mode=agent_on)
                except Exception as e:
                    reply = f"ERR: {e!s}"

                def done() -> None:
                    self._thinking.configure(text="")
                    self._append_bubble("assistant", reply)

                self.after(0, done)

            threading.Thread(target=work, daemon=True).start()
        except Exception:
            pass
