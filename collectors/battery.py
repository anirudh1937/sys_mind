"""Battery status via psutil."""

from __future__ import annotations

from typing import Any

import psutil


def collect_battery() -> dict[str, Any]:
    """
    Return battery percentage, estimated minutes remaining, and AC status.
    Values may be None when no battery is present.
    """
    out: dict[str, Any] = {
        "percent": None,
        "minutes_remaining": None,
        "plugged_in": False,
    }
    try:
        bat = psutil.sensors_battery()
        if bat is None:
            return out
        if bat.percent is not None:
            out["percent"] = int(round(float(bat.percent)))
        out["plugged_in"] = bool(bat.power_plugged)
        if bat.secsleft not in (None, psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN):
            try:
                out["minutes_remaining"] = int(round(float(bat.secsleft) / 60.0))
            except (TypeError, ValueError):
                out["minutes_remaining"] = None
        else:
            out["minutes_remaining"] = None
    except Exception:
        pass
    return out
