"""System actions the PA can run (install software, packages, models, downloads)."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import urllib.request
from typing import Any

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_TIMEOUT = 600


def _run(cmd: list[str], *, cwd: str | None = None, timeout: int = _TIMEOUT) -> tuple[int, str]:
    try:
        p = subprocess.run(
            cmd,
            cwd=cwd or _PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=_CREATE_NO_WINDOW,
        )
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out.strip()[:4000]
    except subprocess.TimeoutExpired:
        return -1, "Command timed out."
    except Exception as e:
        return -1, str(e)


def pip_install(packages: list[str]) -> str:
    pkgs = [p.strip() for p in packages if p.strip()]
    if not pkgs:
        return "No packages specified."
    cmd = [sys.executable, "-m", "pip", "install", *pkgs]
    code, out = _run(cmd)
    return f"pip install {' '.join(pkgs)} → exit {code}\n{out}"


def pip_install_requirements(path: str) -> str:
    p = path if os.path.isabs(path) else os.path.join(_PROJECT_ROOT, path)
    if not os.path.isfile(p):
        return f"File not found: {p}"
    code, out = _run([sys.executable, "-m", "pip", "install", "-r", p])
    return f"pip install -r {p} → exit {code}\n{out}"


def winget_install(package_id: str) -> str:
    pid = package_id.strip()
    if not pid:
        return "No winget package id."
    cmd = [
        "winget",
        "install",
        "--id",
        pid,
        "-e",
        "--accept-package-agreements",
        "--accept-source-agreements",
    ]
    code, out = _run(cmd, timeout=900)
    return f"winget install {pid} → exit {code}\n{out}"


def winget_search(query: str) -> str:
    code, out = _run(["winget", "search", query.strip(), "--count", "15"], timeout=120)
    return f"winget search {query} → exit {code}\n{out}"


def ollama_pull(model: str) -> str:
    name = model.strip()
    if not name:
        return "No model name."
    code, out = _run(["ollama", "pull", name], timeout=900)
    return f"ollama pull {name} → exit {code}\n{out}"


def download_url(url: str, filename: str | None = None) -> str:
    try:
        dest_dir = os.path.join(os.path.expanduser("~"), "Downloads", "SysMind")
        os.makedirs(dest_dir, exist_ok=True)
        if filename:
            safe = re.sub(r'[<>:"/\\|?*]', "_", filename)
            path = os.path.join(dest_dir, safe)
        else:
            name = url.split("/")[-1].split("?")[0] or "download.bin"
            path = os.path.join(dest_dir, re.sub(r'[<>:"/\\|?*]', "_", name))
        urllib.request.urlretrieve(url, path)
        return f"Downloaded to: {path}"
    except Exception as e:
        return f"Download failed: {e!s}"


def run_shell(command: str, *, shell: str = "powershell") -> str:
    cmd = command.strip()
    if not cmd:
        return "Empty command."
    if shell == "cmd":
        full = ["cmd", "/c", cmd]
    else:
        full = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd]
    code, out = _run(full)
    return f"run → exit {code}\n{out}"


def open_downloads_folder() -> str:
    path = os.path.join(os.path.expanduser("~"), "Downloads", "SysMind")
    os.makedirs(path, exist_ok=True)
    os.startfile(path)
    return f"Opened {path}"


def system_report() -> str:
    try:
        from engine.system_profile import build_system_profile, format_profile_text
        from engine.project_advisor import format_recommendations, recommend_projects

        p = build_system_profile()
        return (
            format_profile_text(p)
            + "\n\n"
            + format_recommendations(recommend_projects(limit=3))
        )
    except Exception as e:
        return str(e)


TOOL_HELP = """Agent commands (you approve each action):
• install pip <package>     — Python library into SysMind venv
• install winget <id>       — Windows app (e.g. Python.Python.3.12)
• pull model <name>         — Ollama AI model (e.g. phi3:mini)
• download <url>            — Save file to Downloads/SysMind
• run <command>             — PowerShell command
Slash: /pip X Y | /winget ID | /pull model | /run cmd | /tools

Coach (no approval): ai news | recommend projects | can I run <project> | stanford path"""


def execute_tool(action: str, params: dict[str, Any]) -> str:
    try:
        if action == "pip_install":
            return pip_install(list(params.get("packages", [])))
        if action == "pip_requirements":
            return pip_install_requirements(str(params.get("path", "requirements.txt")))
        if action == "winget_install":
            return winget_install(str(params.get("id", "")))
        if action == "winget_search":
            return winget_search(str(params.get("query", "")))
        if action == "ollama_pull":
            return ollama_pull(str(params.get("model", "")))
        if action == "download":
            return download_url(str(params.get("url", "")), params.get("filename"))
        if action == "run_shell":
            return run_shell(str(params.get("command", "")))
        if action == "open_downloads":
            return open_downloads_folder()
        return f"Unknown action: {action}"
    except Exception as e:
        return f"Action failed: {e!s}"
