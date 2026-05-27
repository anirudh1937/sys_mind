"""Bloomberg-style interactive floating chatbot — 24/7 gateway & helper."""

from __future__ import annotations

import tkinter as tk
import threading
from typing import Any, Callable

import customtkinter as ctk

from ui.components import terminal_button
from ui.theme import BB, Fonts


class FloatingBot(ctk.CTkToplevel):
    """Collapsible floating chatbot: expands to a sleek PA chat panel with alien-robot head."""

    WIDTH = 58
    HEIGHT = 58
    EXP_WIDTH = 350
    EXP_HEIGHT = 520

    def __init__(
        self,
        master: Any,
        *,
        on_open: Callable[[], None],
        on_hide: Callable[[], None] | None = None,
        on_growth: Callable[[], None] | None = None,
        on_tab: Callable[[str], None] | None = None,
        on_quit: Callable[[], None] | None = None,
        get_pa_fn: Callable[[], Any] | None = None,
    ) -> None:
        super().__init__(master)
        self._on_open = on_open
        self._on_hide = on_hide
        self._on_growth = on_growth
        self._on_tab = on_tab
        self._on_quit = on_quit
        self._get_pa_fn = get_pa_fn
        
        self._pa: Any = None
        self._expanded = False
        self._ready = False
        self._moved = False
        self._drag_x = 0
        self._drag_y = 0
        self._menu: ctk.CTkToplevel | None = None
        self._chat_panel: ctk.CTkFrame | None = None

        try:
            self.overrideredirect(True)
            self.attributes("-topmost", True)
        except Exception:
            pass

        self.configure(fg_color=BB.BG, width=self.WIDTH, height=self.HEIGHT)

        self._canvas = tk.Canvas(
            self,
            width=self.WIDTH,
            height=self.HEIGHT,
            bg=BB.BG,
            highlightthickness=2,
            highlightbackground=BB.ORANGE,
            highlightcolor=BB.AMBER,
            cursor="hand2",
        )
        self._canvas.pack(fill="both", expand=True)
        self._draw_icon()
        self._bind_interactions()
        
        # Force window display mapping and lift
        try:
            self.deiconify()
            self.lift()
            self.attributes("-topmost", True)
        except Exception:
            pass
            
        self.after(200, self._place_visible_right)

    def _draw_icon(self) -> None:
        """Draws a premium cybernetic alien/robotic face icon."""
        c = self._canvas
        c.delete("all")
        
        # High-tech card background outline
        c.create_rectangle(2, 2, 56, 56, fill=BB.BG_CARD, outline=BB.BORDER, width=1)
        
        # Futuristic Alien-Robotic angular head silhouette
        # Polygon coords: (Top-left, Top-right, Right-cheek, Chin, Left-cheek)
        head_color = BB.BG_PANEL
        outline_color = BB.GREEN if self._ready else BB.ORANGE
        c.create_polygon(
            16, 12,
            42, 12,
            48, 28,
            29, 48,
            10, 28,
            fill=head_color,
            outline=outline_color,
            width=2,
            smooth=False
        )
        
        # Glowing cybernetic alien visor eyes (Dynamic glowing color)
        visor_color = BB.GREEN if self._ready else BB.CYAN
        c.create_oval(17, 21, 25, 27, fill=visor_color, outline="", tags="visor_eye")
        c.create_oval(33, 21, 41, 27, fill=visor_color, outline="", tags="visor_eye")
        c.create_line(25, 24, 33, 24, fill=visor_color, width=1.5, tags="visor_eye")
        
        # Face detailing lines (chin vents)
        c.create_line(24, 36, 34, 36, fill=BB.GRAY_DIM, width=1)
        c.create_line(26, 40, 32, 40, fill=BB.GRAY_DIM, width=1)
        
        # Futuristic antenna extending from the forehead with a glowing status dot
        c.create_line(29, 12, 29, 6, fill=outline_color, width=1.5)
        
        # Glowing status dot at the tip of the antenna
        dot_color = BB.GREEN if self._ready else BB.AMBER
        self._dot = c.create_oval(25, 2, 33, 10, fill=dot_color, outline="")

    def _bind_interactions(self) -> None:
        for w in (self, self._canvas):
            w.bind("<ButtonPress-1>", self._on_press)
            w.bind("<B1-Motion>", self._on_motion)
            w.bind("<ButtonRelease-1>", self._on_release)
            w.bind("<Button-3>", self._open_menu)

    def _place_visible_right(self) -> None:
        try:
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            # Place at middle-right edge (fully above the taskbar and extremely visible)
            x = sw - self.WIDTH - 24
            y = sh // 2 - self.HEIGHT // 2
            print(f"[DEBUG] Screen size: {sw}x{sh}")
            print(f"[DEBUG] FloatingBot placed at: x={x}, y={y}")
            self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")
        except Exception as e:
            print(f"[DEBUG] Error placing FloatingBot: {e}")

    def _on_press(self, event: Any) -> None:
        self._moved = False
        self._drag_x, self._drag_y = event.x, event.y
        self._close_menu()

    def _on_motion(self, event: Any) -> None:
        if abs(event.x - self._drag_x) > 3 or abs(event.y - self._drag_y) > 3:
            self._moved = True
        try:
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            new_x = self.winfo_x() + event.x - self._drag_x
            new_y = self.winfo_y() + event.y - self._drag_y
            
            w = self.EXP_WIDTH if self._expanded else self.WIDTH
            h = self.EXP_HEIGHT if self._expanded else self.HEIGHT
            new_x = max(0, min(new_x, sw - w))
            new_y = max(0, min(new_y, sh - h))
            
            self.geometry(f"+{new_x}+{new_y}")
        except Exception:
            pass

    def _on_release(self, _event: Any) -> None:
        if not self._moved:
            self.toggle_chat()

    def _on_drag_release(self, _event: Any) -> None:
        self._moved = False

    def toggle_chat(self) -> None:
        self._close_menu()
        self._expanded = not self._expanded
        if self._expanded:
            self._expand_widget()
        else:
            self._collapse_widget()

    def _expand_widget(self) -> None:
        try:
            self._canvas.pack_forget()
            
            # Recalculate dimensions so that the bottom-right corner stays anchored
            x = self.winfo_x()
            y = self.winfo_y()
            br_x = x + self.WIDTH
            br_y = y + self.HEIGHT
            
            new_x = br_x - self.EXP_WIDTH
            new_y = br_y - self.EXP_HEIGHT
            
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            new_x = max(0, min(new_x, sw - self.EXP_WIDTH))
            new_y = max(0, min(new_y, sh - self.EXP_HEIGHT))
            
            self.geometry(f"{self.EXP_WIDTH}x{self.EXP_HEIGHT}+{new_x}+{new_y}")

            # Raise window hierarchy focus
            self.lift()
            self.attributes("-topmost", True)

            # Main expanded chatbot frame
            self._chat_panel = ctk.CTkFrame(
                self,
                fg_color=BB.BG,
                border_color=BB.ORANGE,
                border_width=2,
                corner_radius=0,
            )
            self._chat_panel.pack(fill="both", expand=True)

            # Header Frame
            header = ctk.CTkFrame(self._chat_panel, fg_color=BB.BG_PANEL, height=36, corner_radius=0)
            header.pack(fill="x", side="top")
            header.pack_propagate(False)

            # Mini robotic face inside header
            mini_c = tk.Canvas(header, width=24, height=24, bg=BB.BG_PANEL, highlightthickness=0)
            mini_c.pack(side="left", padx=(8, 4), pady=6)
            # Draw tiny metallic skull in header
            mini_c.create_polygon(
                6, 6,
                18, 6,
                20, 14,
                12, 22,
                4, 14,
                fill=BB.BG_CARD,
                outline=BB.GREEN if self._ready else BB.ORANGE,
                width=1
            )
            mini_c.create_oval(8, 10, 11, 13, fill=BB.CYAN, outline="")
            mini_c.create_oval(13, 10, 16, 13, fill=BB.CYAN, outline="")

            # Title Label
            ctk.CTkLabel(header, text="SYSMIND PA", font=Fonts.HEADLINE, text_color=BB.ORANGE).pack(side="left", padx=2)

            # Collapse Button (▲)
            b_min = ctk.CTkButton(
                header,
                text="▲",
                width=26,
                height=26,
                fg_color=BB.BG_INPUT,
                text_color=BB.ORANGE,
                hover_color=BB.BORDER_HI,
                corner_radius=0,
                command=self.toggle_chat,
                font=("Segoe UI", 9, "bold")
            )
            b_min.pack(side="right", padx=(2, 6), pady=5)

            # Open Full Terminal Button (❐)
            b_term = ctk.CTkButton(
                header,
                text="❐",
                width=26,
                height=26,
                fg_color=BB.BG_INPUT,
                text_color=BB.CYAN,
                hover_color=BB.BORDER_HI,
                corner_radius=0,
                command=self._on_open,
                font=("Segoe UI", 10)
            )
            b_term.pack(side="right", padx=2, pady=5)

            # Bind drag & move events to the header
            for w in (header, mini_c):
                w.bind("<ButtonPress-1>", self._on_press)
                w.bind("<B1-Motion>", self._on_motion)
                w.bind("<ButtonRelease-1>", self._on_drag_release)

            # Status Sub-Header
            sub_header = ctk.CTkFrame(self._chat_panel, fg_color=BB.BG_CARD, height=24, corner_radius=0)
            sub_header.pack(fill="x")
            sub_header.pack_propagate(False)

            self._agent_mode = ctk.BooleanVar(value=True)
            sw_switch = ctk.CTkSwitch(
                sub_header,
                text="AGENT EXEC",
                variable=self._agent_mode,
                progress_color=BB.ORANGE,
                button_color=BB.GRAY,
                font=Fonts.LABEL_SM,
                text_color=BB.GRAY,
                width=80,
                height=18
            )
            sw_switch.pack(side="right", padx=8)

            status_text = "PA ONLINE" if self._ready else "PA OFFLINE"
            status_color = BB.GREEN if self._ready else BB.AMBER
            self._status_lbl = ctk.CTkLabel(sub_header, text=status_text, font=Fonts.MONO_SM, text_color=status_color)
            self._status_lbl.pack(side="left", padx=8)

            # Scrollable session log
            from ui.theme import style_scrollable
            self._scroll = style_scrollable(ctk.CTkScrollableFrame(self._chat_panel), label="FLOATING LOG")
            self._scroll.pack(fill="both", expand=True, padx=6, pady=4)

            # Footer / Input Area
            footer = ctk.CTkFrame(self._chat_panel, fg_color=BB.BG_PANEL, height=44, corner_radius=0)
            footer.pack(fill="x", side="bottom")
            footer.pack_propagate(False)

            from ui.theme import style_entry
            self._entry = style_entry(ctk.CTkEntry(footer, placeholder_text="Ask SysMind...", height=28))
            self._entry.pack(side="left", fill="x", expand=True, padx=(8, 4), pady=8)
            self._entry.bind("<Return>", lambda _e: self._send())

            from ui.theme import style_button
            b_send = ctk.CTkButton(
                footer,
                text="SEND",
                width=50,
                height=28,
                command=self._send,
                corner_radius=0
            )
            style_button(b_send, primary=True)
            b_send.pack(side="right", padx=(4, 8), pady=8)

            self._load_history()
            self._entry.focus_set()
        except Exception as e:
            import traceback
            print("Error expanding SysMind Chat:")
            traceback.print_exc()

    def _collapse_widget(self) -> None:
        try:
            if self._chat_panel:
                self._chat_panel.pack_forget()
                self._chat_panel.destroy()
                self._chat_panel = None
            
            # Put back standard 58x58 canvas
            self._canvas.pack(fill="both", expand=True)
            self._draw_icon()
            
            # Recalculate dimensions so that bottom-right stays anchored
            x = self.winfo_x()
            y = self.winfo_y()
            br_x = x + self.EXP_WIDTH
            br_y = y + self.EXP_HEIGHT
            
            new_x = br_x - self.WIDTH
            new_y = br_y - self.HEIGHT
            
            self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{new_x}+{new_y}")
        except Exception:
            pass

    def _ensure_pa(self) -> Any:
        if self._pa is not None:
            return self._pa
        if self._get_pa_fn:
            self._pa = self._get_pa_fn()
        if self._pa is None:
            try:
                from engine.ai_pa import AIPA
                self._pa = AIPA()
            except Exception:
                pass
        return self._pa

    def _confirm_action(self, description: str) -> bool:
        try:
            from ui.confirm_dialog import ask_confirm
            return ask_confirm(self.winfo_toplevel(), description)
        except Exception:
            return False

    def _append_line(self, prefix: str, text: str, color: str) -> None:
        try:
            row = ctk.CTkFrame(self._scroll, fg_color="transparent")
            row.pack(fill="x", pady=2)
            
            ctk.CTkLabel(
                row, 
                text=prefix, 
                font=Fonts.MONO, 
                text_color=color, 
                width=60, 
                anchor="w"
            ).pack(side="left", padx=(2, 0))
            
            lbl = ctk.CTkLabel(
                row, 
                text=text, 
                font=Fonts.MONO_SM, 
                text_color=BB.WHITE, 
                anchor="w", 
                justify="left",
                wraplength=240
            )
            lbl.pack(side="left", fill="x", expand=True, padx=2)
            
            self.after(50, self._scroll_to_bottom)
        except Exception:
            pass

    def _scroll_to_bottom(self) -> None:
        try:
            self._scroll._parent_canvas.yview_moveto(1.0)
        except Exception:
            pass

    def _load_history(self) -> None:
        try:
            for w in self._scroll.winfo_children():
                w.destroy()
            
            from storage import chat_history
            recent = chat_history.get_recent_messages(50)
            if not recent:
                self._append_line("SYS", "SysMind floating chat active.", BB.GRAY)
            else:
                for row in recent:
                    role = str(row.get("role", "")).strip().lower()
                    text = str(row.get("message", "")).strip()
                    if role == "user":
                        self._append_line("USER", text, BB.CYAN)
                    else:
                        self._append_line("PA", text, BB.AMBER)
        except Exception:
            pass

    def _send(self) -> None:
        try:
            msg = self._entry.get().strip()
            if not msg:
                return
            self._entry.delete(0, "end")
            self._append_line("USER", msg, BB.CYAN)
            
            self._status_lbl.configure(text="THINKING…", text_color=BB.ORANGE)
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
                    try:
                        self._status_lbl.configure(
                            text="PA ONLINE" if self._ready else "PA OFFLINE", 
                            text_color=BB.GREEN if self._ready else BB.AMBER
                        )
                        self._append_line("PA", reply, BB.AMBER)
                    except Exception:
                        pass
                self.after(0, done)
                
            threading.Thread(target=work, daemon=True).start()
        except Exception:
            pass

    def _close_menu(self) -> None:
        try:
            if self._menu:
                self._menu.destroy()
                self._menu = None
        except Exception:
            pass

    def _open_menu(self, _event: Any) -> None:
        self._close_menu()
        try:
            menu = ctk.CTkToplevel(self)
            menu.overrideredirect(True)
            menu.attributes("-topmost", True)
            menu.configure(fg_color=BB.BG_PANEL, border_color=BB.ORANGE, border_width=1)
            self._menu = menu
            x = max(0, self.winfo_rootx() - 130)
            y = max(0, self.winfo_rooty() - 200)
            menu.geometry(f"140x220+{x}+{y}")

            ctk.CTkLabel(menu, text="SYSMIND", font=Fonts.HEADLINE, text_color=BB.ORANGE).pack(
                pady=(8, 4)
            )

            def go(tab: str | None, fn: Callable[[], None] | None = None) -> None:
                self._close_menu()
                if fn:
                    fn()
                elif tab and self._on_tab:
                    self._on_tab(tab)

            terminal_button(menu, "TERMINAL", self._on_open, primary=True).pack(fill="x", padx=6, pady=2)
            if self._on_tab:
                for tab in ("MONITOR", "GROWTH", "PA", "CHARTS", "STORAGE", "ALERTS"):
                    terminal_button(menu, tab, lambda t=tab: go(t, None)).pack(fill="x", padx=6, pady=2)
            if self._on_hide:
                terminal_button(menu, "HIDE BOT", self._on_hide).pack(fill="x", padx=6, pady=2)
            if self._on_quit:
                b = ctk.CTkButton(menu, text="QUIT", command=lambda: (self._close_menu(), self._on_quit()), height=26, corner_radius=0)
                b.configure(fg_color=BB.BG_INPUT, text_color=BB.RED, hover_color=BB.RED)
                b.pack(fill="x", padx=6, pady=(6, 8))
            menu.after(8000, self._close_menu)
        except Exception:
            pass

    def set_pa_ready(self, ready: bool) -> None:
        try:
            self._ready = ready
            self._draw_icon() # Redraw the cybernetic head with glowing green eyes!
            if hasattr(self, "_status_lbl") and self._status_lbl and self._status_lbl.winfo_exists():
                self._status_lbl.configure(
                    text="PA ONLINE" if ready else "PA OFFLINE",
                    text_color=BB.GREEN if ready else BB.AMBER
                )
        except Exception:
            pass
