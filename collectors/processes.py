"""Top processes by CPU usage."""

from __future__ import annotations

import time
from typing import Any

import psutil


def top_processes_by_cpu(limit: int = 10) -> list[dict[str, Any]]:
    """Return top `limit` processes sorted by cpu_percent (descending)."""
    rows: list[dict[str, Any]] = []
    try:
        # Prime CPU counters (first read is often 0.0).
        for p in psutil.process_iter(attrs=["pid", "name"]):
            try:
                p.cpu_percent(interval=None)
            except (psutil.Error, PermissionError):
                continue
    except Exception:
        pass

    try:
        time.sleep(0.2)
    except Exception:
        pass

    try:
        procs = list(psutil.process_iter(attrs=["pid", "name", "memory_info"]))
    except Exception:
        return rows

    scored: list[tuple[float, dict[str, Any]]] = []
    for p in procs:
        try:
            cpu = float(p.cpu_percent(interval=None))
            mem = p.info.get("memory_info")
            mem_mb = round(mem.rss / (1024 * 1024), 2) if mem and mem.rss is not None else 0.0
            name = p.info.get("name") or "unknown"
            pid = int(p.info.get("pid") or 0)
            scored.append(
                (
                    cpu,
                    {
                        "name": str(name),
                        "pid": pid,
                        "cpu_percent": round(cpu, 2),
                        "memory_mb": mem_mb,
                    },
                )
            )
        except (psutil.Error, PermissionError, AttributeError, TypeError):
            continue
        except Exception:
            continue

    scored.sort(key=lambda x: x[0], reverse=True)
    for _, row in scored[:limit]:
        rows.append(row)
    return rows
