"""Parse user chat into executable agent actions."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass
class ParsedAction:
    action: str
    params: dict[str, Any]
    description: str


def parse_user_message(text: str) -> list[ParsedAction]:
    """Return zero or more actions from natural language or slash commands."""
    raw = (text or "").strip()
    if not raw:
        return []

    low = raw.lower()
    if low in ("/tools", "/help tools", "help tools"):
        from engine.agent_tools import TOOL_HELP

        return [
            ParsedAction("help", {}, TOOL_HELP),
        ]

    actions: list[ParsedAction] = []

    # Slash commands
    if low.startswith("/pip "):
        pkgs = raw[5:].split()
        return [
            ParsedAction(
                "pip_install",
                {"packages": pkgs},
                f"Install Python packages: {', '.join(pkgs)}",
            )
        ]
    if low.startswith("/winget "):
        pid = raw[8:].strip()
        return [ParsedAction("winget_install", {"id": pid}, f"Install Windows app: {pid}")]
    if low.startswith("/pull "):
        model = raw[6:].strip()
        return [ParsedAction("ollama_pull", {"model": model}, f"Download Ollama model: {model}")]
    if low.startswith("/run "):
        cmd = raw[5:].strip()
        return [ParsedAction("run_shell", {"command": cmd}, f"Run PowerShell: {cmd[:120]}")]
    if low.startswith("/download "):
        url = raw[10:].strip().split()[0]
        return [ParsedAction("download", {"url": url}, f"Download: {url[:80]}")]
    if low.startswith("/search winget "):
        q = raw[15:].strip()
        return [ParsedAction("winget_search", {"query": q}, f"Search winget: {q}")]

    # Natural language — install pip
    m = re.match(
        r"^(?:please\s+)?install\s+(?:python\s+)?(?:pip\s+)?(?:package\s+)?(.+)$",
        raw,
        re.I,
    )
    if m and "winget" not in low and "software" not in low and "app " not in low:
        pkgs = re.split(r"[\s,]+", m.group(1).strip())
        pkgs = [p for p in pkgs if p and p.lower() not in ("and", "the", "library", "libraries")]
        if pkgs:
            actions.append(
                ParsedAction(
                    "pip_install",
                    {"packages": pkgs},
                    f"Install Python packages: {', '.join(pkgs)}",
                )
            )
            return actions

    m = re.match(
        r"^(?:please\s+)?install\s+(?:winget\s+|software\s+|app\s+)?(.+)$",
        raw,
        re.I,
    )
    if m and ("winget" in low or "software" in low or "app " in low or "." in m.group(1)):
        pid = m.group(1).strip()
        actions.append(
            ParsedAction("winget_install", {"id": pid}, f"Install Windows app: {pid}")
        )
        return actions

    m = re.match(
        r"^(?:please\s+)?(?:pull|download|get)\s+(?:ollama\s+)?(?:model\s+)?(.+)$",
        raw,
        re.I,
    )
    if m and ("model" in low or "ollama" in low or ":" in m.group(1) or "llama" in low or "phi" in low):
        model = m.group(1).strip()
        actions.append(
            ParsedAction("ollama_pull", {"model": model}, f"Download Ollama model: {model}")
        )
        return actions

    m = re.match(r"^(?:please\s+)?download\s+(https?://\S+)", raw, re.I)
    if m:
        actions.append(
            ParsedAction("download", {"url": m.group(1)}, f"Download: {m.group(1)[:80]}")
        )
        return actions

    m = re.match(r"^(?:please\s+)?run\s+(.+)$", raw, re.I)
    if m:
        actions.append(
            ParsedAction("run_shell", {"command": m.group(1).strip()}, f"Run: {m.group(1)[:100]}")
        )
        return actions

    m = re.match(r"^(?:please\s+)?search\s+winget\s+(.+)$", raw, re.I)
    if m:
        actions.append(
            ParsedAction("winget_search", {"query": m.group(1).strip()}, f"Search winget: {m.group(1)}")
        )
        return actions

    return actions
