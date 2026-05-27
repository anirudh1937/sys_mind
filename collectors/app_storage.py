"""
Scan Program Files folders for per-app disk usage (top N by size).
"""

from __future__ import annotations

import os
from typing import Any


def _dir_size_bytes(path: str) -> int:
    total = 0
    try:
        for root, _dirs, files in os.walk(path):
            for fname in files:
                fp = os.path.join(root, fname)
                try:
                    total += os.path.getsize(fp)
                except (OSError, PermissionError):
                    continue
    except (OSError, PermissionError):
        pass
    return total


def scan_program_files_storage(top_n: int = 15) -> list[dict[str, Any]]:
    """
    For each immediate subfolder under Program Files (x86) and Program Files,
    compute total size. Return top `top_n` apps by size (GB), descending.
    """
    roots = [
        os.environ.get("ProgramFiles", r"C:\Program Files"),
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    ]
    sizes: dict[str, float] = {}

    for base in roots:
        if not base or not os.path.isdir(base):
            continue
        try:
            names = os.listdir(base)
        except (OSError, PermissionError):
            continue
        except Exception:
            continue

        for name in names:
            full = os.path.join(base, name)
            if not os.path.isdir(full):
                continue
            key = name
            try:
                b = _dir_size_bytes(full)
                gb = b / (1024**3)
                sizes[key] = sizes.get(key, 0.0) + gb
            except Exception:
                continue

    items = sorted(sizes.items(), key=lambda kv: kv[1], reverse=True)
    out: list[dict[str, Any]] = []
    for app_name, gb in items[:top_n]:
        out.append({"app": app_name, "size_gb": round(float(gb), 2)})
    return out
