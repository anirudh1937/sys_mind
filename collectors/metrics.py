"""
Live system metrics via psutil. Intended to run about every 5 seconds.
Network rates use delta from the previous call.
"""

from __future__ import annotations

import time
from typing import Any

import psutil

_last_net = None
_last_net_time: float | None = None


def collect_metrics() -> dict[str, Any]:
    """Collect CPU, RAM, disk C:, and network throughput into one dictionary."""
    result: dict[str, Any] = {
        "cpu_percent": 0.0,
        "ram_used_gb": 0.0,
        "ram_total_gb": 0.0,
        "ram_percent": 0.0,
        "disk_c_free_gb": 0.0,
        "disk_c_total_gb": 0.0,
        "disk_percent_used": 0.0,
        "net_bytes_sent_per_sec": 0.0,
        "net_bytes_recv_per_sec": 0.0,
    }

    try:
        # Non-blocking: accurate after the first few calls (e.g. 5s polling loop).
        result["cpu_percent"] = float(psutil.cpu_percent(interval=None))
    except Exception:
        pass

    try:
        vm = psutil.virtual_memory()
        result["ram_percent"] = float(vm.percent)
        result["ram_total_gb"] = round(vm.total / (1024**3), 2)
        result["ram_used_gb"] = round(vm.used / (1024**3), 2)
    except Exception:
        pass

    try:
        du = psutil.disk_usage("C:\\")
        result["disk_c_total_gb"] = round(du.total / (1024**3), 2)
        result["disk_c_free_gb"] = round(du.free / (1024**3), 2)
        if du.total > 0:
            result["disk_percent_used"] = round(100.0 * (1.0 - du.free / du.total), 2)
    except Exception:
        pass

    global _last_net, _last_net_time
    try:
        now = time.monotonic()
        current = psutil.net_io_counters()
        if _last_net is not None and _last_net_time is not None:
            dt = now - _last_net_time
            if dt > 0:
                result["net_bytes_sent_per_sec"] = max(
                    0.0, (current.bytes_sent - _last_net.bytes_sent) / dt
                )
                result["net_bytes_recv_per_sec"] = max(
                    0.0, (current.bytes_recv - _last_net.bytes_recv) / dt
                )
        _last_net = current
        _last_net_time = now
    except Exception:
        pass

    return result
