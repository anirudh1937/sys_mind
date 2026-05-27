# SysMind — Global Project Stack

Local Windows desktop PA: live telemetry, SQLite history, reminders, anomaly toasts, and Ollama chat with injected system context.

---

## 1. Runtime & platform

| Layer | Choice |
|--------|--------|
| OS | Windows 10/11 |
| Language | Python 3.10+ (venv at `venv/`) |
| UI toolkit | **CustomTkinter** (dark theme, 1100×700) |
| Local LLM runtime | **Ollama** @ `http://localhost:11434` |
| Model | **`phi3:mini`** (adaptive `num_ctx` / `num_predict` from free RAM) |
| Entry point | `python app.py` |

---

## 2. Python dependencies (`requirements.txt`)

| Package | Role |
|---------|------|
| `customtkinter` | Desktop UI (5 tabs) |
| `psutil` | CPU, RAM, disk, network, processes, battery |
| `langchain` + `langchain-community` + `langchain-classic` + `langchain-core` | `Ollama` LLM + `ConversationChain` + `ConversationBufferWindowMemory` |
| `ollama` | (installed; optional direct client; app uses LangChain → Ollama HTTP) |
| `plyer` | Primary Windows toast notifications |
| `win10toast` | Toast fallback if plyer fails |
| `schedule` | Reminder checker every 60s |
| `matplotlib` | History tab line charts (`FigureCanvasTkAgg`) |
| `requests` | Ollama health probe (`engine/ollama_health.py`) |

---

## 3. Repository layout

```
F:\sys_mind agent\
├── app.py                      # Main window, tabs, background daemons
├── requirements.txt            # Pip dependencies (incl. win10toast)
├── PROJECT_STACK.md            # This document
├── reminders.json              # Created at runtime — user reminders
├── metrics.db                  # Created at runtime — time-series metrics
├── chat_history.db             # Created at runtime — PA chat log
├── venv/                       # Virtual environment (not app source)
│
├── collectors/                 # Live system probes (psutil / filesystem)
│   ├── metrics.py              # CPU, RAM, disk C:, network B/s
│   ├── processes.py            # Top 10 by CPU
│   ├── battery.py              # %, minutes, AC
│   ├── app_storage.py          # Program Files scan → top 15 apps by GB
│   └── health_score.py         # 0–100 score + Good/Fair/Critical
│
├── storage/                    # SQLite persistence
│   ├── db.py                   # metrics table + insert / query by hours
│   └── chat_history.py         # chat table + save / recent / memory helper
│
├── engine/                     # Business logic & background services
│   ├── context_builder.py      # System prompt block before each LLM turn
│   ├── ai_pa.py                # AIPA class — Ollama chat + memory hydrate
│   ├── ollama_health.py        # RAM-aware options, readiness check, errors
│   ├── anomaly.py              # CPU/RAM/disk alerts (30s, 10m cooldown)
│   ├── reminder.py             # reminders.json + schedule thread
│   └── notifier.py             # plyer → win10toast fallback
│
└── ui/                         # CustomTkinter tab frames
    ├── tab_dashboard.py        # Live bars + health score (5s refresh)
    ├── tab_storage.py          # Top 10 apps by size (background scan)
    ├── tab_reminders.py        # Add/delete reminders
    ├── tab_pa.py               # Chat UI + Ollama status + AIPA
    └── tab_history.py          # CPU/RAM/disk charts (1h / 6h / 24h)
```

---

## 4. Application architecture

```mermaid
flowchart TB
    subgraph UI["CustomTkinter UI"]
        D[Dashboard]
        S[Storage]
        R[Reminders]
        P[PA Chat]
        H[History]
    end

    subgraph Collectors["collectors/"]
        M[metrics]
        PR[processes]
        B[battery]
        AS[app_storage]
        HS[health_score]
    end

    subgraph Engine["engine/"]
        CB[context_builder]
        AI[ai_pa / AIPA]
        OH[ollama_health]
        AN[anomaly]
        RM[reminder]
        NT[notifier]
    end

    subgraph Storage["storage/"]
        DB[(metrics.db)]
        CH[(chat_history.db)]
    end

    subgraph External["External"]
        OLL[Ollama phi3:mini]
        WIN[Windows toasts]
    end

    D --> M
    D --> HS
    S --> AS
    P --> AI
    P --> CH
    H --> DB
    AI --> CB
    CB --> M
    CB --> B
    CB --> HS
    AI --> OLL
    OH --> OLL
    app[app.py] --> DB
    app --> M
    app --> AN
    app --> RM
    AN --> NT
    RM --> NT
    NT --> WIN
    AI --> CH
```

---

## 5. Background threads (all `daemon=True`)

| Thread | Interval | Action |
|--------|----------|--------|
| `metrics-writer` | 5s | `metrics.collect_metrics()` → `db.insert_metric()` |
| `anomaly-detector` | 30s | Alert if CPU>85%, RAM>90%, disk>95% (10m cooldown per type) |
| `reminder-scheduler` | 60s | `check_reminders()` → toast, mark done |
| `ollama-health` (startup) | once | If Ollama not ready → desktop notification |
| UI workers | on demand | Storage scan, dashboard refresh, PA `chat()`, Ollama status label |

---

## 6. Data flows

### Metrics pipeline
`psutil` → `collectors/metrics.py` → every 5s → `metrics.db` → `HistoryTab` charts.

### PA chat pipeline
1. User sends message → `chat_history.db` (user row).
2. `context_builder.build_live_context(include_processes=False)` → `Ollama.system`.
3. `ConversationChain.predict` with **RAM-tiered** `num_ctx` (2048 → 1024 → 512 → 256 retry).
4. Response → `chat_history.db` (assistant row).
5. On `AIPA()` init: last **10 messages** hydrated into `ConversationBufferWindowMemory` (skips prior Ollama error replies).

### Reminders
`reminders.json` ← UI → `schedule` loop → `notifier` at due time.

---

## 7. SQLite schemas

**metrics.db — `metrics`**
- `id`, `timestamp`, `cpu_percent`, `ram_percent`, `disk_percent`, `net_sent`, `net_recv`

**chat_history.db — `chat`**
- `id`, `timestamp`, `role` (`user` | `assistant`), `message`

---

## 8. Ollama tuning (this machine)

Observed failure at default context: `failed to allocate compute pp buffers` when RAM is ~90%+ used.

**SysMind mitigations:**
- `get_ollama_options()` reads `psutil.virtual_memory()` and lowers `num_ctx` / `num_predict`.
- `AIPA.chat()` retries with 512 then **256** context on memory/500 errors.
- PA context skips slow `processes` scan (`include_processes=False`).
- `check_ollama_ready()` + PA tab status line + startup toast if not ready.

**Model load vs context:** `num_ctx` only shrinks the *context window*; Ollama still needs ~2+ GiB **free RAM** to load `phi3:mini` weights. If you see `model requires more system memory than is available`, close browsers/IDEs until ~2 GiB is free, then retry.

**Manual fixes if chat still fails:** close heavy apps, free disk on `C:`, run `ollama run phi3:mini` once, or `ollama pull phi3:mini`.

---

## 9. UI tabs summary

| Tab | Key imports | Refresh |
|-----|-------------|---------|
| Dashboard | `metrics`, `health_score`, `battery` | 5s `after()` |
| Storage | `app_storage` | Manual Refresh (thread) |
| Reminders | `reminder` | On add/delete |
| PA Chat | `AIPA`, `chat_history`, `ollama_health` | On send (thread) |
| History | `db`, matplotlib | 1h / 6h / 24h buttons |

---

## 10. How to run

```powershell
Set-Location "F:\sys_mind agent"
.\venv\Scripts\activate
pip install -r requirements.txt   # if needed (win10toast now listed)
python app.py
```

**Prerequisites:** Ollama running, `phi3:mini` pulled, enough free RAM for smallest context tier.

---

## 11. What was added in the latest pass

- `engine/ollama_health.py` — readiness probe, RAM-aware options, clearer errors  
- `engine/ai_pa.py` — memory hydration from DB, tiered Ollama retry, lighter context  
- `storage/chat_history.py` — `get_messages_for_memory()`  
- `ui/tab_pa.py` — Ollama status label (green/orange)  
- `app.py` — startup Ollama notification if unavailable  
- `requirements.txt` — pinned project dependencies including **win10toast**  
- `PROJECT_STACK.md` — this global stack reference  

---

*Last updated: build includes all 18 original modules plus Ollama hardening and project stack documentation.*
