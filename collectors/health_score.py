"""Simple 0–100 system health score from resource usage."""

from __future__ import annotations


def compute_health_score(
    cpu_percent: float,
    ram_percent: float,
    disk_percent: float,
    battery_percent: float | None,
    *,
    plugged_in: bool = False,
) -> tuple[int, str]:
    """
    Start at 100 and subtract for stressed resources or low unplugged battery.
    Returns (score, status label).
    """
    try:
        score = 100.0
        if cpu_percent > 80:
            score -= min(35.0, (cpu_percent - 80) * 1.5)
        if ram_percent > 85:
            score -= min(35.0, (ram_percent - 85) * 2.0)
        if disk_percent > 90:
            score -= min(30.0, (disk_percent - 90) * 2.5)
        if battery_percent is not None and battery_percent < 20 and not plugged_in:
            score -= min(25.0, (20 - battery_percent) * 1.2)

        score_i = int(round(max(0.0, min(100.0, score))))
        if score_i >= 70:
            status = "Good"
        elif score_i >= 40:
            status = "Fair"
        else:
            status = "Critical"
        return score_i, status
    except Exception:
        return 50, "Fair"
