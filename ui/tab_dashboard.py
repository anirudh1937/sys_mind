"""Bloomberg-style live systems dashboard."""

from __future__ import annotations

import threading
from typing import Any

import customtkinter as ctk

from collectors import health_score, metrics
from ui.components import MetricCard, SectionBar, panel
from ui.theme import BB, Fonts, metric_color, style_label


class DashboardTab(ctk.CTkFrame):
    REFRESH_MS = 5000

    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, fg_color=BB.BG, corner_radius=0, **kwargs)

        SectionBar(self, "SYSTEM MONITOR — LIVE").pack(fill="x", padx=0, pady=(0, 6))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=8, pady=4)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        left = panel(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        grid = ctk.CTkFrame(left, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=8, pady=8)
        for c in range(3):
            grid.grid_columnconfigure(c, weight=1, uniform="m")
        for r in range(2):
            grid.grid_rowconfigure(r, weight=1, uniform="m")

        self._cpu = MetricCard(grid, "CPU", "Processor load")
        self._cpu.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self._ram = MetricCard(grid, "RAM", "Memory")
        self._ram.grid(row=0, column=1, sticky="nsew", padx=4, pady=4)
        self._disk = MetricCard(grid, "DSK", "Disk C:")
        self._disk.grid(row=0, column=2, sticky="nsew", padx=4, pady=4)
        self._net = MetricCard(grid, "NET", "Network")
        self._net.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        self._bat = MetricCard(grid, "PWR", "Power")
        self._bat.grid(row=1, column=1, sticky="nsew", padx=4, pady=4)
        self._hlth_label = ctk.CTkFrame(grid, fg_color=BB.BG_INPUT, border_color=BB.BORDER, border_width=1)
        self._hlth_label.grid(row=1, column=2, sticky="nsew", padx=4, pady=4)
        style_label(ctk.CTkLabel(self._hlth_label, text="SYS", anchor="w"), dim=True).pack(
            anchor="w", padx=10, pady=(8, 0)
        )
        style_label(ctk.CTkLabel(self._hlth_label, text="Health index", anchor="w"), dim=True).pack(
            anchor="w", padx=10
        )
        self._hlth_val = ctk.CTkLabel(self._hlth_label, text="—", anchor="w")
        style_label(self._hlth_val, value=True).pack(anchor="w", padx=10, pady=4)
        self._hlth_sub = ctk.CTkLabel(self._hlth_label, text="", anchor="w")
        style_label(self._hlth_sub, dim=True).pack(anchor="w", padx=10, pady=(0, 8))

        right = panel(body)
        right.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(right, text="HEALTH", font=Fonts.HEADLINE, text_color=BB.ORANGE).pack(
            pady=(16, 8)
        )
        self._score = ctk.CTkLabel(right, text="—", font=("Consolas", 56, "bold"), text_color=BB.GREEN)
        self._score.pack(pady=8)
        self._status = ctk.CTkLabel(right, text="—", font=Fonts.MONO, text_color=BB.GRAY)
        self._status.pack(pady=4)
        style_label(
            ctk.CTkLabel(
                right,
                text="Composite score from\nCPU • RAM • Disk • Battery",
                justify="center",
            ),
            dim=True,
        ).pack(pady=16, padx=8)

        foot = ctk.CTkLabel(
            self,
            text="REFRESH 5s  |  DATA: PSUTIL LOCAL  |  SYSMIND TERMINAL",
            font=Fonts.TICKER,
            text_color=BB.GRAY_DIM,
        )
        foot.pack(side="bottom", anchor="w", padx=12, pady=6)

        self._schedule_refresh()

    def _schedule_refresh(self) -> None:
        try:
            self.after(self.REFRESH_MS, self._refresh)
        except Exception:
            pass

    def _refresh(self) -> None:
        def work() -> None:
            try:
                from collectors import battery

                m = metrics.collect_metrics()
                b = battery.collect_battery()
                bp = b.get("percent")
                plugged = bool(b.get("plugged_in"))
                cpu = float(m.get("cpu_percent", 0) or 0)
                ram_pct = float(m.get("ram_percent", 0) or 0)
                disk_pct = float(m.get("disk_percent_used", 0) or 0)
                score, status = health_score.compute_health_score(
                    cpu, ram_pct, disk_pct,
                    float(bp) if bp is not None else None,
                    plugged_in=plugged,
                )

                def apply() -> None:
                    try:
                        ru = float(m.get("ram_used_gb", 0) or 0)
                        rt = float(m.get("ram_total_gb", 0) or 0)
                        df = float(m.get("disk_c_free_gb", 0) or 0)
                        dt = float(m.get("disk_c_total_gb", 0) or 0)
                        ns = float(m.get("net_bytes_sent_per_sec", 0) or 0) / 1024.0
                        nr = float(m.get("net_bytes_recv_per_sec", 0) or 0) / 1024.0
                        self._cpu.update(f"{cpu:.1f}%", "UTILIZATION", cpu)
                        self._ram.update(f"{ram_pct:.1f}%", f"{ru:.1f}/{rt:.1f} GB", ram_pct)
                        self._disk.update(f"{disk_pct:.1f}%", f"{df:.1f} GB FREE / {dt:.1f} GB", disk_pct)
                        self._net.update(f"↑{ns:.0f} ↓{nr:.0f}", "KB/s", None)
                        if bp is None:
                            self._bat.update("N/A", "DESKTOP", None)
                        else:
                            self._bat.update(
                                f"{int(bp)}%",
                                "AC" if plugged else "BATTERY",
                                float(bp),
                            )
                        col = metric_color(100 - score, invert=False)
                        if score >= 70:
                            col = BB.GREEN
                        elif score >= 40:
                            col = BB.AMBER
                        else:
                            col = BB.RED
                        self._score.configure(text=str(score), text_color=col)
                        self._status.configure(text=status.upper(), text_color=col)
                        self._hlth_val.configure(text=str(score), text_color=col)
                        self._hlth_sub.configure(text=status.upper())
                    except Exception:
                        pass
                    self._schedule_refresh()

                self.after(0, apply)
            except Exception:
                self.after(0, self._schedule_refresh)

        threading.Thread(target=work, daemon=True).start()
