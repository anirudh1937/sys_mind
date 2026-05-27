"""Hardware upgrade recommendations from live laptop profile."""

from __future__ import annotations

from typing import Any

from engine.system_profile import build_system_profile, format_profile_text


def recommend_upgrades(profile: dict[str, Any] | None = None) -> str:
    p = profile or build_system_profile()
    if p.get("error"):
        return "Could not read system profile."

    ram_total = float(p.get("ram_total_gb", 0) or 0)
    ram_free = float(p.get("ram_available_gb", 0) or 0)
    disk_free = float(p.get("disk_free_gb", 0) or 0)
    gpu = p.get("gpu", {})
    vram = float(gpu.get("vram_total_gb", 0) or 0)
    has_train_gpu = bool(gpu.get("gpu_usable_for_training"))
    gpus = gpu.get("gpus", [])
    gpu_name = gpus[0].get("name", "integrated/unknown") if gpus else "unknown"

    lines = [
        "HARDWARE UPGRADE PLAN (for Stanford-range AI work)",
        "================================================",
        format_profile_text(p),
        "",
        "RECOMMENDED TARGET SPEC (aim here when you upgrade):",
        "  RAM: 32 GB (minimum 16 GB for serious local LLM work)",
        "  GPU: NVIDIA 12+ GB VRAM (RTX 3060 12GB / 4060 Ti 16GB / 4070+)",
        "  Disk: 100+ GB free on SSD for datasets and models",
        "  CPU: 8+ cores (you have: %s threads)" % p.get("cpu_cores", "?"),
        "",
        "YOUR GAPS & ACTIONS:",
    ]

    if ram_total < 16:
        lines.append(
            f"  [RAM] You have {ram_total:.0f} GB total — PRIORITY: upgrade to 16–32 GB DDR4/DDR5 "
            "(check Crucial/Kingston configurator for your laptop model)."
        )
    elif ram_total < 32:
        lines.append(
            f"  [RAM] {ram_total:.0f} GB is OK to start; 32 GB helps fine-tuning and large datasets."
        )
    else:
        lines.append(f"  [RAM] {ram_total:.0f} GB — strong for local AI.")

    if ram_free < 2:
        lines.append(
            f"  [RAM NOW] Only {ram_free:.1f} GB free — close apps before training; upgrade soon."
        )

    if disk_free < 20:
        lines.append(
            f"  [DISK] Only {disk_free:.1f} GB free — free space or add external SSD for models/data."
        )

    if not has_train_gpu:
        lines.append(
            f"  [GPU] Current: {gpu_name} — no CUDA training GPU detected."
        )
        lines.append(
            "        Option A: Cloud GPU now (Colab Pro, Lambda, RunPod) — build portfolio immediately."
        )
        lines.append(
            "        Option B: Desktop/laptop with NVIDIA GPU (see targets above) for local training."
        )
    elif vram < 8:
        lines.append(
            f"  [GPU] {gpu_name} (~{vram:.1f} GB VRAM) — OK for small models; 12+ GB for 7B fine-tunes."
        )
    else:
        lines.append(f"  [GPU] {gpu_name} (~{vram:.1f} GB VRAM) — good for many local projects.")

    lines.extend(
        [
            "",
            "SHOPPING CHECKLIST:",
            "  1. Laptop RAM kit (matched to your model)",
            "  2. External 1TB NVMe USB enclosure if internal disk is full",
            "  3. eGPU only if your machine supports Thunderbolt (advanced)",
            "",
            "Until upgraded: use cloud Colab links from AI Growth tab for heavy projects.",
        ]
    )
    return "\n".join(lines)
