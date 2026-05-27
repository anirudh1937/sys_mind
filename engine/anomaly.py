"""Background anomaly notifications with cooldown."""

from __future__ import annotations

import threading
import time
from typing import Any

from collectors import metrics

from engine import notifier

_COOLDOWN_SEC = 600
_last_fired: dict[str, float] = {}


def _should_fire(kind: str) -> bool:
    now = time.monotonic()
    last = _last_fired.get(kind, 0.0)
    if now - last < _COOLDOWN_SEC:
        return False
    _last_fired[kind] = now
    return True


def _tick_once() -> None:
    try:
        m = metrics.collect_metrics()
        cpu = float(m.get("cpu_percent", 0) or 0)
        ram = float(m.get("ram_percent", 0) or 0)
        disk = float(m.get("disk_percent_used", 0) or 0)
    except Exception:
        return

    try:
        if cpu > 85 and _should_fire("cpu"):
            notifier.send_notification("SysMind alert", f"High CPU usage: {cpu:.1f}%")
    except Exception:
        pass
    try:
        if ram > 90 and _should_fire("ram"):
            notifier.send_notification("SysMind alert", f"High RAM usage: {ram:.1f}%")
    except Exception:
        pass
    try:
        if disk > 95 and _should_fire("disk"):
            notifier.send_notification("SysMind alert", f"High disk usage on C: {disk:.1f}%")
    except Exception:
        pass


def start_anomaly_detector_background() -> threading.Thread:
    def loop() -> None:
        while True:
            try:
                _tick_once()
            except Exception:
                pass
            time.sleep(30.0)

    t = threading.Thread(target=loop, name="anomaly-detector", daemon=True)
    t.start()
    return t
