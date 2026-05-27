"""
Assemble a single system-context string for the LLM before each chat turn.
"""

from __future__ import annotations

from collectors import battery, health_score, metrics, processes

try:
    from engine.growth_coach import build_coach_context_block as _coach_block
except Exception:

    def _coach_block() -> str:
        return ""


def build_live_context(*, include_processes: bool = True) -> str:
    """Build structured live system state; resilient to partial collector failures."""
    cpu = ram_used = ram_total = ram_pct = disk_free = disk_total = disk_pct = 0.0
    net_sent = net_recv = 0.0
    battery_pct: str = "N/A"
    plugged_s = "unknown"
    top_name = "N/A"
    top_cpu = 0.0
    score = 50
    status = "Fair"

    try:
        m = metrics.collect_metrics()
        cpu = float(m.get("cpu_percent", 0) or 0)
        ram_used = float(m.get("ram_used_gb", 0) or 0)
        ram_total = float(m.get("ram_total_gb", 0) or 0)
        ram_pct = float(m.get("ram_percent", 0) or 0)
        disk_free = float(m.get("disk_c_free_gb", 0) or 0)
        disk_total = float(m.get("disk_c_total_gb", 0) or 0)
        disk_pct = float(m.get("disk_percent_used", 0) or 0)
        net_sent = float(m.get("net_bytes_sent_per_sec", 0) or 0) / 1024.0
        net_recv = float(m.get("net_bytes_recv_per_sec", 0) or 0) / 1024.0
    except Exception:
        pass

    plugged = False
    try:
        b = battery.collect_battery()
        p = b.get("percent")
        battery_pct = str(p) if p is not None else "N/A"
        plugged = bool(b.get("plugged_in"))
        plugged_s = "yes" if plugged else "no"
    except Exception:
        pass

    if include_processes:
        try:
            tops = processes.top_processes_by_cpu(10)
            if tops:
                top_name = str(tops[0].get("name", "N/A"))
                top_cpu = float(tops[0].get("cpu_percent", 0) or 0)
        except Exception:
            pass

    try:
        bp = None
        if battery_pct != "N/A":
            bp = float(battery_pct)
        score, status = health_score.compute_health_score(
            cpu, ram_pct, disk_pct, bp, plugged_in=plugged
        )
    except Exception:
        pass

    return (
        "You are SysMind, a personal AI assistant for this specific Windows laptop.\n\n"
        "LIVE SYSTEM STATE RIGHT NOW:\n"
        f"- CPU: {cpu:.1f}% used\n"
        f"- RAM: {ram_used:.2f}GB of {ram_total:.2f}GB used ({ram_pct:.1f}%)\n"
        f"- Disk C: {disk_free:.2f}GB free of {disk_total:.2f}GB ({disk_pct:.1f}% used)\n"
        f"- Battery: {battery_pct}% | Plugged in: {plugged_s}\n"
        f"- Network: {net_sent:.1f} KB/s up, {net_recv:.1f} KB/s down\n"
        f"- Top process: {top_name} at {top_cpu:.1f}% CPU\n"
        f"- System health score: {score}/100 ({status})\n\n"
        "Answer all questions using this real data. Be specific, concise, and helpful.\n\n"
        "AGENT MODE: You can ask the user to approve actions such as: install pip packages, "
        "install apps via winget, pull Ollama models, download URLs, or run PowerShell. "
        "Examples: 'install pip pandas', 'install winget Microsoft.VisualStudioCode', "
        "'pull model phi3:mini', 'download https://example.com/file.zip'. "
        "Slash commands: /pip, /winget, /pull, /run, /tools"
        + _coach_block()
    )
