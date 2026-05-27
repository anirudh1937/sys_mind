"""Keep Ollama running and warm up phi3:mini when RAM allows."""

from __future__ import annotations

import os
import shutil
import subprocess
import threading
import time

import requests

from engine.ollama_health import OLLAMA_BASE, OLLAMA_MODEL, check_ollama_ready, get_ollama_options

_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def is_ollama_api_up() -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


def _find_ollama_exe() -> str | None:
    try:
        path = shutil.which("ollama")
        if path:
            return path
    except Exception:
        pass
    candidates = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Ollama", "ollama.exe"),
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


def ensure_ollama_running() -> bool:
    """Start `ollama serve` if the API is down."""
    if is_ollama_api_up():
        return True
    exe = _find_ollama_exe()
    if not exe:
        return False
    try:
        subprocess.Popen(
            [exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=_CREATE_NO_WINDOW,
        )
        for _ in range(20):
            time.sleep(0.5)
            if is_ollama_api_up():
                return True
    except Exception:
        pass
    return is_ollama_api_up()


def warmup_model() -> tuple[bool, str]:
    """Load model into memory with a tiny generate when possible."""
    try:
        if not ensure_ollama_running():
            return False, "Ollama API not available"
        opts = {**get_ollama_options(), "num_predict": 4}
        r = requests.post(
            f"{OLLAMA_BASE}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": "OK",
                "stream": False,
                "options": opts,
            },
            timeout=180,
        )
        if r.status_code == 200:
            return True, "Model warmed up"
        err = r.text[:200]
        try:
            err = str(r.json().get("error", err))
        except Exception:
            pass
        return False, err
    except Exception as e:
        return False, str(e)


def start_ollama_keeper_background(on_status=None) -> threading.Thread:
    """Daemon: ensure Ollama up, retry warmup every 2 minutes when not ready."""

    def loop() -> None:
        while True:
            try:
                ensure_ollama_running()
                ok, msg = check_ollama_ready()
                if not ok:
                    wok, wmsg = warmup_model()
                    ok, msg = (wok, wmsg) if wok else (ok, msg)
                if on_status:
                    try:
                        on_status(ok, msg)
                    except Exception:
                        pass
            except Exception:
                pass
            time.sleep(120)

    t = threading.Thread(target=loop, name="ollama-keeper", daemon=True)
    t.start()
    return t
