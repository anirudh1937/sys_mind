"""Open cloud GPU notebooks for portfolio projects."""

from __future__ import annotations

import json
import os
import webbrowser
from typing import Any

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROJECTS_PATH = os.path.join(_PROJECT_ROOT, "data", "ai_projects.json")

# Curated starter notebooks (public, free tier friendly)
DEFAULT_COLAB = {
    "llm-finetune-peft": "https://colab.research.google.com/github/huggingface/notebooks/blob/main/examples/language_modeling.ipynb",
    "rag-production": "https://colab.research.google.com/github/pixegami/langchain-rag-tutorial/blob/main/RAG.ipynb",
    "diffusion-lora": "https://colab.research.google.com/github/huggingface/notebooks/blob/main/diffusers/svd_finetune_demo.ipynb",
    "agent-framework": "https://colab.research.google.com/github/langchain-ai/langchain/blob/master/docs/docs/integrations/document_loaders/colab.ipynb",
    "mlops-pipeline": "https://colab.research.google.com/github/GoogleCloudPlatform/vertex-ai-samples/blob/main/notebooks/community/ml_ops/stage3_mlops_mlflow.ipynb",
    "kaggle-competition": "https://colab.research.google.com/github/lextuga/ultimate-pytorch-tensorflow-gpu-installation/blob/main/Ultimate_Pytorch_Tensorflow_GPU_Installation.ipynb",
    "vision-finetune": "https://colab.research.google.com/github/huggingface/notebooks/blob/main/examples/image_classification.ipynb",
    "rl-simulation": "https://colab.research.google.com/github/keras-team/keras-io/blob/master/examples/rl/actor_critic_cartpole.ipynb",
    "ai-safety-redteam": "https://colab.research.google.com/github/google/generative-ai-docs/blob/main/site/en/gemma/docs/lora_tuning.ipynb",
    "speech-whisper": "https://colab.research.google.com/github/huggingface/notebooks/blob/main/examples/automatic_speech_recognition.ipynb",
    "paper-replication": "https://colab.research.google.com/github/huggingface/notebooks/blob/main/examples/text_classification.ipynb",
    "on-device-llm": "https://colab.research.google.com/github/ollama/ollama-python/blob/main/examples/colab.ipynb",
}

GENERIC_COLAB = "https://colab.research.google.com/#create=true"


def get_colab_url(project_id_or_title: str) -> str:
    key = project_id_or_title.lower().strip()
    try:
        with open(_PROJECTS_PATH, encoding="utf-8") as f:
            projects = json.load(f)
        for p in projects:
            if key in str(p.get("id", "")).lower() or key in str(p.get("title", "")).lower():
                return str(p.get("colab_url") or DEFAULT_COLAB.get(p.get("id", ""), GENERIC_COLAB))
    except Exception:
        pass
    for pid, url in DEFAULT_COLAB.items():
        if key in pid or key.replace(" ", "-") in pid:
            return url
    return GENERIC_COLAB


def open_colab_for_project(project_id_or_title: str) -> str:
    url = get_colab_url(project_id_or_title)
    try:
        webbrowser.open(url)
        return f"Opened Colab in browser:\n{url}"
    except Exception as e:
        return f"Colab URL: {url}\n(Could not open browser: {e!s})"


def list_colab_projects() -> str:
    try:
        with open(_PROJECTS_PATH, encoding="utf-8") as f:
            projects = json.load(f)
        lines = ["CLOUD GPU NOTEBOOKS (say 'open colab <project>' or use AI Growth tab):"]
        for p in projects:
            if p.get("cloud_ok"):
                pid = p.get("id", "")
                url = p.get("colab_url") or DEFAULT_COLAB.get(pid, GENERIC_COLAB)
                lines.append(f"  • {p.get('title')}")
                lines.append(f"    open colab {pid}")
                lines.append(f"    {url[:70]}...")
        return "\n".join(lines)
    except Exception:
        return "Project list unavailable."
