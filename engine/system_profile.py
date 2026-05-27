"""Full real-time laptop profile for project compatibility."""

from __future__ import annotations

import os
import platform
import subprocess
from typing import Any

import psutil

from collectors import battery, metrics

_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _gpu_info() -> dict[str, Any]:
    gpus: list[dict[str, Any]] = []
    try:
        p = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.free,driver_version",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=8,
            creationflags=_CREATE_NO_WINDOW,
        )
        if p.returncode == 0 and p.stdout.strip():
            for line in p.stdout.strip().splitlines():
                parts = [x.strip() for x in line.split(",")]
                if len(parts) >= 3:
                    gpus.append(
                        {
                            "name": parts[0],
                            "vram_total_mb": float(parts[1]) if parts[1] else 0,
                            "vram_free_mb": float(parts[2]) if parts[2] else 0,
                            "driver": parts[3] if len(parts) > 3 else "",
                        }
                    )
    except Exception:
        pass
    if not gpus:
        try:
            p = subprocess.run(
                ["wmic", "path", "win32_VideoController", "get", "name"],
                capture_output=True,
                text=True,
                timeout=8,
                creationflags=_CREATE_NO_WINDOW,
            )
            if p.stdout:
                for line in p.stdout.splitlines()[1:]:
                    name = line.strip()
                    if name:
                        gpus.append({"name": name, "vram_total_mb": 0, "vram_free_mb": 0})
        except Exception:
            pass
    total_vram = sum(g.get("vram_total_mb", 0) or 0 for g in gpus) / 1024.0
    has_nvidia = any("nvidia" in str(g.get("name", "")).lower() for g in gpus)
    return {
        "gpus": gpus,
        "vram_total_gb": round(total_vram, 2),
        "has_nvidia": has_nvidia,
        "gpu_usable_for_training": has_nvidia and total_vram >= 4,
    }


def build_system_profile() -> dict[str, Any]:
    """Snapshot of this machine for advisor + PA context."""
    try:
        m = metrics.collect_metrics()
        vm = psutil.virtual_memory()
        bat = battery.collect_battery()
        gpu = _gpu_info()
        disk = psutil.disk_usage("C:\\")
        return {
            "hostname": platform.node(),
            "os": f"{platform.system()} {platform.release()}",
            "cpu_cores": psutil.cpu_count(logical=True) or 0,
            "cpu_percent": float(m.get("cpu_percent", 0) or 0),
            "ram_total_gb": round(vm.total / (1024**3), 2),
            "ram_available_gb": round(vm.available / (1024**3), 2),
            "ram_percent": float(vm.percent),
            "disk_free_gb": round(disk.free / (1024**3), 2),
            "disk_percent_used": float(m.get("disk_percent_used", 0) or 0),
            "battery_percent": bat.get("percent"),
            "plugged_in": bat.get("plugged_in"),
            "gpu": gpu,
            "python": platform.python_version(),
            "project_root": os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        }
    except Exception:
        return {"error": "profile_unavailable"}


def format_profile_text(profile: dict[str, Any]) -> str:
    if profile.get("error"):
        return "System profile unavailable."
    gpu = profile.get("gpu", {})
    gpus = gpu.get("gpus", [])
    gpu_names = ", ".join(str(g.get("name", "?")) for g in gpus[:2]) or "No discrete GPU detected"
    return (
        f"Machine: {profile.get('os')} | {profile.get('cpu_cores')} CPU threads\n"
        f"RAM: {profile.get('ram_available_gb')}GB free / {profile.get('ram_total_gb')}GB total "
        f"({profile.get('ram_percent')}% used)\n"
        f"Disk C: {profile.get('disk_free_gb')}GB free ({profile.get('disk_percent_used')}% used)\n"
        f"GPU: {gpu_names} | VRAM ~{gpu.get('vram_total_gb', 0)}GB | "
        f"Training-ready GPU: {'yes' if gpu.get('gpu_usable_for_training') else 'no (use cloud GPU later)'}"
    )
