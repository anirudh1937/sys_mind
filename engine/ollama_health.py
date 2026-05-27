"""Ollama connectivity and model readiness checks."""

from __future__ import annotations

import json
from typing import Any

import requests

OLLAMA_BASE = "http://localhost:11434"
OLLAMA_MODEL = "phi3:mini"
# Tuned for laptops with limited free RAM (e.g. ~8 GB total).
def get_ollama_options() -> dict[str, Any]:
    """Pick context size from available RAM so generation does not OOM."""
    try:
        import psutil

        vm = psutil.virtual_memory()
        avail_gb = vm.available / (1024**3)
        if vm.percent > 88 or avail_gb < 0.8:
            return {"num_ctx": 256, "num_predict": 128, "num_thread": 1}
        if vm.percent > 75 or avail_gb < 1.5:
            return {"num_ctx": 1024, "num_predict": 256, "num_thread": 2}
        return {"num_ctx": 2048, "num_predict": 384, "num_thread": 2}
    except Exception:
        return {"num_ctx": 1024, "num_predict": 256, "num_thread": 2}


OLLAMA_OPTIONS: dict[str, Any] = get_ollama_options()


def get_active_model() -> str:
    """Detect which models are installed and choose the best lightweight fallback if phi3 is missing."""
    default_model = "phi3:mini"
    try:
        resp = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=3)
        if resp.status_code == 200:
            models = resp.json().get("models", [])
            names = [m.get("name", "") for m in models]
            
            # Prefer phi3:mini
            for name in names:
                if "phi3" in name:
                    return name
            # Fallback to tinyllama
            for name in names:
                if "tinyllama" in name:
                    return name
            # Fallback to qwen (e.g. qwen2.5:0.5b)
            for name in names:
                if "qwen" in name:
                    return name
            if names:
                return names[0]
    except Exception:
        pass
    return default_model


OLLAMA_MODEL = get_active_model()


def check_ollama_ready() -> tuple[bool, str]:
    """
    Return (ok, message). Verifies the API is up and active model can generate briefly.
    """
    active_model = get_active_model()
    try:
        tags = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=8)
        if tags.status_code != 200:
            return False, f"Ollama API returned {tags.status_code}."
        names = [m.get("name", "") for m in tags.json().get("models", [])]
        if not names:
            return False, "No models installed. Run: ollama run tinyllama"
    except requests.exceptions.ConnectionError:
        return False, "Ollama is not running. Start the Ollama app or run: ollama serve"
    except Exception as e:
        return False, f"Cannot reach Ollama: {e!s}"

    probe_options = [
        {**get_ollama_options(), "num_predict": 8},
        {"num_ctx": 256, "num_predict": 8, "num_thread": 1},
    ]
    last_err = ""
    for opts in probe_options:
        try:
            probe = requests.post(
                f"{OLLAMA_BASE}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": "Reply with exactly: OK",
                    "stream": False,
                    "options": opts,
                },
                timeout=120,
            )
            if probe.status_code == 200:
                return True, f"{OLLAMA_MODEL} is ready at {OLLAMA_BASE}"
            last_err = probe.text[:400]
            try:
                last_err = str(probe.json().get("error", last_err))
            except Exception:
                pass
            low = last_err.lower()
            if "memory" not in low and "allocate" not in low:
                break
        except requests.exceptions.Timeout:
            return False, "Ollama timed out on first load (model may still be loading). Try again."
        except Exception as e:
            return False, f"Model test error: {e!s}"

    hint = ""
    if "memory" in last_err.lower() or "requires" in last_err.lower() or "allocate" in last_err.lower():
        hint = " Close other apps; SysMind uses minimal context on low RAM."
    return False, f"Model test failed: {last_err}{hint}"


def format_ollama_error(exc: Exception) -> str:
    """Turn LangChain / HTTP errors into actionable text."""
    text = str(exc)
    try:
        if "Details:" in text:
            raw = text.split("Details:", 1)[1].strip()
            if raw.startswith("{"):
                data = json.loads(raw)
                inner = data.get("error", raw)
                text = f"{text.split('Details:')[0].strip()} {inner}"
    except Exception:
        pass
    hint = ""
    low = text.lower()
    if "connection" in low or "refused" in low or "11434" in low:
        hint = " Start Ollama (ollama serve) and ensure phi3:mini is pulled."
    elif "memory" in low or "requires" in low or "500" in low:
        hint = (
            " Your machine may be low on RAM. Close heavy apps; SysMind already limits context. "
            "Retry after a minute or run: ollama run phi3:mini"
        )
    return (
        "Could not reach Ollama or the model failed. "
        f"Ensure Ollama is running at {OLLAMA_BASE} with model {OLLAMA_MODEL}. "
        f"Details: {text}{hint}"
    )
