"""Startup update: deps check, news, Ollama, health."""

from __future__ import annotations

import os
import subprocess
import sys
from typing import Any


def run_health_check() -> dict[str, Any]:
    results: dict[str, Any] = {"ok": True, "steps": []}

    def step(name: str, ok: bool, detail: str = "") -> None:
        results["steps"].append({"name": name, "ok": ok, "detail": detail[:300]})
        if not ok:
            results["ok"] = False

    try:
        import customtkinter  # noqa: F401
        import psutil  # noqa: F401
        import requests  # noqa: F401
        step("imports", True)
    except Exception as e:
        step("imports", False, str(e))

    try:
        from collectors import metrics
        m = metrics.collect_metrics()
        step("metrics", True, f"cpu={m.get('cpu_percent')}% ram={m.get('ram_percent')}%")
    except Exception as e:
        step("metrics", False, str(e))

    try:
        from engine.ollama_keeper import ensure_ollama_running
        step("ollama_api", ensure_ollama_running())
    except Exception as e:
        step("ollama_api", False, str(e))

    try:
        from engine.ollama_health import check_ollama_ready
        ok, msg = check_ollama_ready()
        step("ollama_model", ok, msg)
    except Exception as e:
        step("ollama_model", False, str(e))

    try:
        from storage.industry_news import fetch_and_store_news
        n, _ = fetch_and_store_news()
        step("ai_news", True, f"{n} new items")
    except Exception as e:
        step("ai_news", False, str(e))

    try:
        from engine.project_advisor import recommend_projects
        step("projects_db", len(recommend_projects(limit=1)) > 0)
    except Exception as e:
        step("projects_db", False, str(e))

    return results


def pip_install_requirements() -> tuple[bool, str]:
    req = __file__
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "requirements.txt")
    if not os.path.isfile(path):
        return False, "requirements.txt missing"
    try:
        p = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", path, "-q"],
            capture_output=True,
            text=True,
            timeout=300,
        )
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode == 0, out[:500]
    except Exception as e:
        return False, str(e)


def run_full_bootstrap() -> str:
    lines = ["SysMind bootstrap..."]
    ok, pip_out = pip_install_requirements()
    lines.append(f"pip: {'OK' if ok else 'warn'} {pip_out[:80]}")
    hc = run_health_check()
    for s in hc.get("steps", []):
        mark = "OK" if s.get("ok") else "FAIL"
        lines.append(f"  [{mark}] {s.get('name')}: {s.get('detail', '')}")
    lines.append(f"Overall: {'READY' if hc.get('ok') else 'PARTIAL — check FAIL lines'}")
    return "\n".join(lines)
