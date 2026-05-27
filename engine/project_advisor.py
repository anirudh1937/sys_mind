"""Match AI portfolio projects to real-time laptop capabilities."""

from __future__ import annotations

import json
import os
from typing import Any

from engine.system_profile import build_system_profile, format_profile_text

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROJECTS_PATH = os.path.join(_PROJECT_ROOT, "data", "ai_projects.json")


def load_projects() -> list[dict[str, Any]]:
    try:
        with open(_PROJECTS_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def assess_project_fit(project: dict[str, Any], profile: dict[str, Any]) -> dict[str, Any]:
    """Can this laptop run it now, later with GPU, or cloud only?"""
    if profile.get("error"):
        return {"verdict": "unknown", "score": 0, "notes": ["Profile unavailable"]}

    ram_free = float(profile.get("ram_available_gb", 0) or 0)
    ram_total = float(profile.get("ram_total_gb", 0) or 0)
    disk_free = float(profile.get("disk_free_gb", 0) or 0)
    gpu = profile.get("gpu", {})
    vram_gb = float(gpu.get("vram_total_gb", 0) or 0)
    train_gpu = bool(gpu.get("gpu_usable_for_training"))

    min_ram = float(project.get("min_ram_gb", 8))
    min_vram = float(project.get("min_vram_gb", 0))
    needs_gpu = bool(project.get("gpu_required"))
    cloud_ok = bool(project.get("cloud_ok", True))

    notes: list[str] = []
    score = 50

    if ram_free >= min_ram:
        score += 25
        notes.append(f"RAM OK ({ram_free:.1f}GB free ≥ {min_ram}GB need).")
    elif ram_total >= min_ram:
        score += 10
        notes.append(f"RAM tight now; close apps (need {min_ram}GB, have {ram_free:.1f}GB free).")
    else:
        score -= 20
        notes.append(f"RAM below spec ({ram_total:.1f}GB total < {min_ram}GB). Plan cloud or RAM upgrade.")

    if disk_free < 5:
        score -= 15
        notes.append(f"Disk very low ({disk_free:.1f}GB free) — free space before datasets.")

    if needs_gpu and min_vram > 0:
        if train_gpu and vram_gb >= min_vram:
            score += 25
            notes.append(f"GPU OK for this project (~{vram_gb:.1f}GB VRAM).")
        elif train_gpu:
            score += 10
            notes.append(f"GPU present but VRAM may be tight ({vram_gb:.1f}GB < {min_vram}GB).")
        else:
            score -= 5
            notes.append("No training GPU on this laptop — start on cloud (Colab/Lambda/RunPod).")
    elif not needs_gpu:
        score += 15
        notes.append("CPU/cloud-friendly project — good fit to start now.")

    if score >= 75:
        verdict = "run_now"
    elif score >= 50:
        verdict = "run_partial"
    elif cloud_ok:
        verdict = "cloud_recommended"
    else:
        verdict = "upgrade_required"

    return {
        "verdict": verdict,
        "score": min(100, max(0, score)),
        "notes": notes,
        "cloud_ok": cloud_ok,
    }


def recommend_projects(
    *,
    tier: str | None = None,
    limit: int = 5,
    include_stretch: bool = True,
) -> list[dict[str, Any]]:
    profile = build_system_profile()
    projects = load_projects()
    if tier:
        projects = [p for p in projects if p.get("tier") == tier]
    ranked: list[tuple[int, dict[str, Any]]] = []
    for p in projects:
        fit = assess_project_fit(p, profile)
        ranked.append((fit["score"], {**p, "fit": fit}))
    ranked.sort(key=lambda x: (-x[0], x[1].get("portfolio_value", "")))
    out = [r[1] for r in ranked[:limit]]
    if include_stretch:
        stanford = [p for p in load_projects() if p.get("tier") == "stanford"]
        for p in stanford:
            if p not in out and len(out) < limit + 2:
                fit = assess_project_fit(p, profile)
                out.append({**p, "fit": fit, "stretch": True})
    return out[: limit + 2]


def format_recommendations(projects: list[dict[str, Any]]) -> str:
    if not projects:
        return "No projects in database."
    lines = ["HIGH-VALUE AI PROJECTS FOR YOUR PORTFOLIO (Stanford-range path):"]
    for i, p in enumerate(projects, 1):
        fit = p.get("fit", {})
        verdict = fit.get("verdict", "?")
        tag = {
            "run_now": "[OK] START ON THIS LAPTOP",
            "run_partial": "[~] PARTIAL ON LAPTOP",
            "cloud_recommended": "[CLOUD] USE GPU CLOUD (build portfolio now)",
            "upgrade_required": "[UPGRADE] NEED BETTER HARDWARE",
        }.get(verdict, verdict)
        stretch = " [STRETCH GOAL]" if p.get("stretch") else ""
        lines.append(f"\n{i}. {p.get('title')}{stretch} — {tag}")
        lines.append(f"   Tier: {p.get('tier')} | Value: {p.get('portfolio_value')}")
        lines.append(f"   {p.get('summary')}")
        lines.append(f"   Why: {p.get('why')}")
        for n in fit.get("notes", [])[:3]:
            lines.append(f"   • {n}")
    lines.append(
        "\nGROWTH PATH: Ship 1 accessible project on this PC → 1 cloud GPU project → "
        "1 Stanford-tier replication with public writeup (blog + GitHub)."
    )
    return "\n".join(lines)


def format_single_project_check(project_id_or_title: str) -> str:
    profile = build_system_profile()
    projects = load_projects()
    key = project_id_or_title.lower().strip()
    proj = None
    for p in projects:
        if key in str(p.get("id", "")).lower() or key in str(p.get("title", "")).lower():
            proj = p
            break
    if not proj:
        return f"No project matching '{project_id_or_title}'. Try 'recommend projects'."
    fit = assess_project_fit(proj, profile)
    header = format_profile_text(profile)
    verdict = fit.get("verdict")
    return (
        f"{header}\n\nPROJECT: {proj.get('title')}\n"
        f"Verdict: {verdict} (fit score {fit.get('score')}/100)\n"
        + "\n".join(f"• {n}" for n in fit.get("notes", []))
        + "\n\n"
        + (
            "You can still build this for portfolio on cloud GPUs while planning a better system."
            if verdict in ("cloud_recommended", "upgrade_required")
            else "Good candidate to start on this machine."
        )
    )
