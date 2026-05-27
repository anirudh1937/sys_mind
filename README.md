<p align="center">
  <img src="assets/sysmind_icon.png" alt="SysMind Logo" width="80"/>
</p>

<h1 align="center">🧠 SysMind — Personal AI System Monitor & Assistant</h1>

<p align="center">
  <strong>A Bloomberg Terminal-inspired, always-on desktop AI assistant for Windows that monitors your system, manages your AI career growth, and acts as your personal intelligent co-pilot — all running locally with Ollama.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/Ollama-Local_LLM-green?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama"/>
  <img src="https://img.shields.io/badge/UI-CustomTkinter-orange?style=for-the-badge" alt="CustomTkinter"/>
  <img src="https://img.shields.io/badge/Platform-Windows_10%2F11-0078D4?style=for-the-badge&logo=windows&logoColor=white" alt="Windows"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License"/>
</p>

---

## 📸 Screenshots

### System Monitor Dashboard — Live Telemetry
![SysMind System Monitor Dashboard showing live CPU, RAM, Disk, Network, Power, and Health Index metrics in a Bloomberg Terminal-style dark interface with orange accent colors. The dashboard displays real-time system statistics including 0.0% CPU utilization, 82.3% RAM usage (6.4/7.8 GB), 94.9% Disk C usage (7.6 GB free of 143.7 GB), network throughput, 28% battery power on AC, and a composite health score of 88/100 rated GOOD. A cybernetic floating bot widget is visible in the lower-right corner of the monitor panel.](screenshots/dashboard_monitor.png)

### AI Growth Terminal — Industry Intelligence & Portfolio Advisor
![SysMind AI Growth Terminal showing the Industry & Portfolio tab with AI news updates from MIT Tech Review covering topics like AI content machines, Musk vs Altman, Anduril smart glasses for warfare, Google I/O expectations, and Elon Musk's OpenAI lawsuit verdict. Below the news feed, the Stanford-range growth path displays high-value AI project recommendations personalized to the user's hardware, including MLOps pipelines, Kaggle competitions, on-device LLM apps, and speech pipelines — each annotated with cloud/local compatibility, RAM constraints, and disk space warnings. The query bar at the bottom accepts natural language commands like 'ai news', 'recommend projects', and 'stanford path'.](screenshots/growth_terminal.png)

---

## 🚀 What is SysMind?

**SysMind** is a fully local, privacy-first desktop application that transforms your Windows laptop into an intelligent, self-aware workstation. It combines:

- 🖥️ **Real-time system monitoring** — CPU, RAM, disk, network, battery, and process tracking with live-updating Bloomberg-style dashboards
- 🤖 **AI Personal Assistant (PA)** — Conversational AI powered by Ollama (phi3:mini) that understands your exact system state in real-time and can execute system actions
- 📈 **AI Career Growth Coach** — Personalized project recommendations, industry news aggregation, GPU upgrade planning, and Stanford-range portfolio guidance
- 🔔 **Smart Alerts & Anomaly Detection** — Automatic desktop notifications when CPU > 85%, RAM > 90%, or disk > 95%
- ⏰ **Reminder System** — Time-based reminders with desktop toast notifications
- 📊 **Historical Analytics** — Time-series charts of system metrics (1h / 6h / 24h windows)
- 🛠️ **Agent Mode** — The PA can install packages, pull Ollama models, run PowerShell commands, and download files — with user confirmation for every action

> **Everything runs locally on your machine. No data leaves your laptop. No cloud APIs. No subscriptions.**

---

## 🏗️ Architecture Overview

SysMind follows a modular, layered architecture with clean separation between data collection, business logic, persistence, and presentation:

```
┌─────────────────────────────────────────────────────────────────┐
│                    SysMind Desktop Application                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   ┌─────────────────── UI Layer (CustomTkinter) ──────────────┐ │
│   │  Dashboard │ Growth │ Storage │ Alerts │ PA Chat │ Charts  │ │
│   │  FloatingBot (24/7 overlay widget with chat panel)         │ │
│   │  System Tray Icon (pystray — minimize to tray)             │ │
│   └────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│   ┌──────────── Engine Layer (Business Logic) ────────────────┐ │
│   │  ai_pa.py           — LLM conversation with memory        │ │
│   │  context_builder.py — Real-time system prompt injection    │ │
│   │  agent_tools.py     — pip/winget/ollama/shell execution    │ │
│   │  action_parser.py   — Natural language → tool dispatch     │ │
│   │  growth_coach.py    — AI career advisor & news coach       │ │
│   │  project_advisor.py — Hardware-aware project matcher       │ │
│   │  system_profile.py  — Full machine capability snapshot     │ │
│   │  anomaly.py         — Threshold-based alert engine         │ │
│   │  reminder.py        — Scheduled reminder system            │ │
│   │  notifier.py        — Windows toast notifications          │ │
│   │  ollama_health.py   — RAM-aware LLM tuning & health probe │ │
│   │  ollama_keeper.py   — Background Ollama lifecycle manager  │ │
│   │  bootstrap.py       — Full system health check pipeline    │ │
│   │  upgrade_advisor.py — GPU/hardware upgrade recommendations │ │
│   │  weekly_digest.py   — Periodic summary generation          │ │
│   │  colab_links.py     — Google Colab notebook launcher       │ │
│   └────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│   ┌──────────── Data Layer ───────────────────────────────────┐ │
│   │  collectors/        — psutil-based system probes           │ │
│   │  storage/           — SQLite persistence (metrics + chat)  │ │
│   │  data/              — AI project catalog (JSON)            │ │
│   └────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│   ┌──────────── External ─────────────────────────────────────┐ │
│   │  Ollama (localhost:11434) — phi3:mini local LLM            │ │
│   │  Windows Toast API (plyer / win10toast fallback)           │ │
│   │  RSS Feeds (MIT Tech Review AI, industry news)             │ │
│   └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Architecture Diagram (Mermaid)

```mermaid
flowchart TB
    subgraph UI["CustomTkinter UI"]
        D[Dashboard]
        S[Storage]
        R[Reminders]
        P[PA Chat]
        H[History Charts]
        G[Growth Terminal]
        FB[Floating Bot Widget]
    end

    subgraph Collectors["collectors/"]
        M[metrics.py]
        PR[processes.py]
        B[battery.py]
        AS[app_storage.py]
        HS[health_score.py]
    end

    subgraph Engine["engine/"]
        CB[context_builder]
        AI[ai_pa / AIPA]
        AT[agent_tools]
        OH[ollama_health]
        AN[anomaly detector]
        RM[reminder scheduler]
        NT[notifier]
        GC[growth_coach]
        PA[project_advisor]
        SP[system_profile]
        UA[upgrade_advisor]
    end

    subgraph Storage["storage/"]
        DB[(metrics.db)]
        CH[(chat_history.db)]
        IND[(ai_industry.db)]
    end

    subgraph External["External Services"]
        OLL[Ollama phi3:mini]
        WIN[Windows Toasts]
        RSS[RSS News Feeds]
    end

    D --> M & HS & B
    S --> AS
    P --> AI
    P --> CH
    H --> DB
    G --> GC & PA & RSS
    FB --> AI

    AI --> CB --> M & B & HS
    AI --> OLL
    AI --> AT
    OH --> OLL
    GC --> PA --> SP --> M
    GC --> IND

    app[app.py] --> DB & M & AN & RM
    AN --> NT --> WIN
    RM --> NT
    AI --> CH
```

---

## 📁 Project Structure

```
sys_mind/
├── app.py                          # Main entry point — window, tabs, background daemons
├── requirements.txt                # Python dependencies
├── Install_Autostart.bat           # One-click Windows autostart installer
├── PROJECT_STACK.md                # Internal technical stack reference
├── .gitignore                      # Git ignore rules
│
├── assets/                         # Static assets
│   └── sysmind_icon.png            # Application icon (tray + taskbar)
│
├── collectors/                     # Real-time system data probes (psutil)
│   ├── __init__.py
│   ├── metrics.py                  # CPU%, RAM (used/total/%), disk C: (free/total/%), network B/s
│   ├── processes.py                # Top 10 processes by CPU usage
│   ├── battery.py                  # Battery %, minutes remaining, AC power status
│   ├── app_storage.py              # Scan Program Files → top 15 installed apps by disk size (GB)
│   └── health_score.py             # Composite 0–100 health score (CPU + RAM + disk + battery)
│
├── engine/                         # Core business logic & background services
│   ├── __init__.py
│   ├── ai_pa.py                    # AIPA class — Ollama LLM chat with rolling memory & retry tiers
│   ├── context_builder.py          # Builds real-time system prompt injected before every LLM turn
│   ├── agent_tools.py              # Executable actions: pip install, winget, ollama pull, shell, download
│   ├── action_parser.py            # Natural language → structured tool dispatch (regex-based)
│   ├── agent_executor.py           # Orchestrates tool execution with user confirmation
│   ├── growth_coach.py             # AI career coach: news, projects, Stanford-range guidance
│   ├── project_advisor.py          # Hardware-aware AI project recommender (JSON catalog → fit scoring)
│   ├── system_profile.py           # Full machine snapshot (CPU, RAM, GPU/VRAM, disk, battery, OS)
│   ├── upgrade_advisor.py          # GPU & hardware upgrade recommendations based on current specs
│   ├── weekly_digest.py            # Periodic summary of system health + AI industry trends
│   ├── bootstrap.py                # Full system health check pipeline (runs at startup)
│   ├── colab_links.py              # Google Colab notebook URLs for cloud GPU projects
│   ├── ollama_health.py            # Ollama readiness probe, RAM-aware context tuning, error formatting
│   ├── ollama_keeper.py            # Background thread to ensure Ollama stays running
│   ├── anomaly.py                  # Threshold alerts: CPU>85%, RAM>90%, disk>95% (10min cooldown)
│   ├── reminder.py                 # JSON-based reminder storage + schedule thread
│   ├── notifier.py                 # Windows desktop notifications (plyer → win10toast fallback)
│   └── single_instance.py          # Mutex lock — prevents duplicate SysMind instances
│
├── storage/                        # SQLite persistence layer
│   ├── __init__.py
│   ├── db.py                       # metrics table: insert, query by time range (1h/6h/24h)
│   ├── chat_history.py             # chat table: save messages, recent history, memory hydration
│   └── industry_news.py            # AI industry news storage & RSS fetching
│
├── data/                           # Static data files
│   ├── ai_projects.json            # Curated AI project catalog with requirements & portfolio value
│   └── digest_state.json           # Weekly digest tracking state
│
├── scripts/                        # Utility & deployment scripts
│   ├── start_sysmind.bat           # Launch script (activates venv + runs app.py)
│   ├── restart_sysmind.ps1         # PowerShell restart script
│   ├── install_autostart.ps1       # PowerShell autostart installer
│   └── update_and_run.ps1          # Git pull + pip install + launch
│
├── ui/                             # CustomTkinter UI components
│   ├── __init__.py
│   ├── theme.py                    # Bloomberg Terminal color palette, fonts, widget style functions
│   ├── components.py               # Reusable UI components (SectionBar, TerminalHeader, buttons)
│   ├── tab_dashboard.py            # MONITOR tab — live CPU/RAM/disk/net/battery bars + health score
│   ├── tab_growth.py               # GROWTH tab — AI news, projects, specs, digest, GPU plan, Colab
│   ├── tab_storage.py              # STORAGE tab — top installed apps by disk size
│   ├── tab_reminders.py            # ALERTS tab — add/view/delete time-based reminders
│   ├── tab_pa.py                   # PA tab — full chat interface with Ollama status indicator
│   ├── tab_history.py              # CHARTS tab — matplotlib time-series (1h/6h/24h)
│   ├── bot_widget.py               # Floating Bot — 58×58 cybernetic icon that expands to chat panel
│   ├── confirm_dialog.py           # Modal confirmation dialog for agent actions
│   └── tray_icon.py                # System tray icon with context menu (pystray)
│
└── screenshots/                    # Screenshots for documentation
    ├── dashboard_monitor.png
    └── growth_terminal.png
```

---

## ✨ Features in Detail

### 🖥️ 1. System Monitor Dashboard (MONITOR Tab)

The main dashboard provides a Bloomberg Terminal-style live telemetry view with 5-second auto-refresh:

| Metric | Source | Visual |
|--------|--------|--------|
| **CPU Utilization** | `psutil.cpu_percent()` | Percentage + color-coded progress bar (green → amber → red) |
| **RAM Usage** | `psutil.virtual_memory()` | Used/Total GB + percentage bar |
| **Disk C:** | `psutil.disk_usage('C:\\')` | Free/Total GB + usage percentage bar |
| **Network I/O** | `psutil.net_io_counters()` | Upload/download KB/s with live delta |
| **Battery/Power** | `psutil.sensors_battery()` | Percentage + AC/battery status |
| **Health Index** | Composite algorithm | 0–100 score combining CPU, RAM, disk, battery → GOOD/FAIR/CRITICAL |

The health score uses a weighted algorithm:
- **CPU weight**: High CPU → score penalty
- **RAM weight**: High RAM → larger penalty (most impactful)
- **Disk weight**: >95% usage → critical penalty
- **Battery bonus**: Plugged in → small bonus

### 📈 2. AI Growth Terminal (GROWTH Tab)

A career intelligence terminal that combines real-time AI industry news with personalized project recommendations:

- **NEWS** — Fetches latest AI news from MIT Technology Review RSS feeds, stored in SQLite
- **PROJECTS** — Recommends AI portfolio projects ranked by your laptop's actual hardware capabilities
- **SPECS** — Full real-time system profile (CPU, RAM, GPU/VRAM, disk, battery, OS)
- **DIGEST** — Weekly summary combining system health trends + AI industry updates
- **GPU PLAN** — Hardware upgrade recommendations (GPU, RAM, SSD) based on your goals
- **COLAB** — One-click Google Colab links for projects that need cloud GPU
- **SYNC** — Full bootstrap: health check + news fetch + project refresh

**Project Advisor Intelligence:**
Each project in the catalog (`data/ai_projects.json`) is scored against your real hardware:
- RAM available vs. required
- GPU/VRAM presence and capacity
- Disk space for datasets
- Verdict: `RUN_NOW` | `RUN_PARTIAL` | `CLOUD_RECOMMENDED` | `UPGRADE_REQUIRED`

### 🤖 3. AI Personal Assistant (PA Tab + Floating Bot)

The PA is backed by a local Ollama instance running `phi3:mini` and has real-time system awareness:

**Context Injection**: Before every chat turn, `context_builder.py` injects live system state into the LLM's system prompt — CPU%, RAM used/free, disk space, battery, network, health score, top process, and growth coach context.

**Memory**: Uses `ConversationBufferWindowMemory` (k=5 turns) hydrated from the SQLite chat history on startup. Failed Ollama replies are automatically excluded from memory.

**RAM-Adaptive Retry**: When the system is under memory pressure, the PA automatically retries with progressively smaller context windows:
1. Tier 1: Full RAM-based options (auto-calculated from free RAM)
2. Tier 2: `num_ctx=512, num_predict=192`
3. Tier 3: `num_ctx=256, num_predict=128`

**Agent Mode**: The PA can execute real system actions (with user confirmation):
| Command | Action |
|---------|--------|
| `install pip <package>` | Install Python package into venv |
| `install winget <id>` | Install Windows app via winget |
| `pull model <name>` | Pull an Ollama model |
| `download <url>` | Download file to `~/Downloads/SysMind/` |
| `run <command>` | Execute PowerShell command |

### 👾 4. Floating Bot Widget

A 58×58 pixel cybernetic alien-robot head that floats above all windows:
- **Always-on-top** — Draggable, stays visible on your desktop 24/7
- **Click to expand** — Opens a full chat panel (350×520) with message history
- **Status indicator** — Antenna dot glows green (PA online) or amber (PA offline)
- **Right-click menu** — Quick access to all tabs, terminal, hide, or quit
- **Agent Mode toggle** — Switch between conversational and action-execution modes

### 🔔 5. Smart Alerts & Anomaly Detection

Background thread (30-second interval) monitors system vitals:
- **CPU > 85%** → Desktop toast notification
- **RAM > 90%** → Desktop toast notification
- **Disk > 95%** → Desktop toast notification
- **10-minute cooldown** per alert type to prevent notification spam

### ⏰ 6. Reminders (ALERTS Tab)

Simple but effective reminder system:
- Add reminders with natural time descriptions
- Stored in `reminders.json`
- Background scheduler checks every 60 seconds
- Fires Windows toast notifications at due time
- Mark as done / delete from UI

### 📊 7. Historical Charts (CHARTS Tab)

Matplotlib-powered time-series visualizations in Bloomberg dark theme:
- **CPU %** over time
- **RAM %** over time
- **Disk %** over time
- Time windows: **1 hour** | **6 hours** | **24 hours**
- Data sourced from `metrics.db` (5-second granularity)

### 💾 8. Storage Analysis (STORAGE Tab)

Scans `Program Files` and `Program Files (x86)` to find the top 15 installed applications by disk size. Useful for identifying space hogs when disk is running low.

---

## 🎨 Design System

SysMind uses a custom **Bloomberg Terminal-inspired** design language:

### Color Palette

| Token | Hex | Usage |
|-------|-----|-------|
| `BG` | `#000000` | Primary background |
| `BG_PANEL` | `#0d0d0d` | Panel backgrounds |
| `BG_CARD` | `#141414` | Card surfaces |
| `ORANGE` | `#ff6600` | Primary accent, headlines, active tabs |
| `AMBER` | `#ffaa00` | Warning states, secondary accent |
| `GREEN` | `#00c853` | Healthy metrics, online status |
| `RED` | `#ff1744` | Critical metrics, danger actions |
| `CYAN` | `#00e5ff` | User messages, info highlights |
| `WHITE` | `#f0f0f0` | Primary text |
| `GRAY` | `#8a8a8a` | Secondary text |

### Typography

- **Display**: Consolas 22pt Bold
- **Headlines**: Consolas 14pt Bold
- **Monospace**: Consolas 12pt (primary UI font)
- **Labels**: Segoe UI 10pt Bold

---

## ⚙️ Installation & Setup

### Prerequisites

1. **Python 3.10+** — [Download](https://www.python.org/downloads/)
2. **Ollama** — [Download](https://ollama.com/download) (required for AI PA features)
3. **Windows 10 or 11**

### Step-by-Step Installation

```powershell
# 1. Clone the repository
git clone https://github.com/anirudh1937/sys_mind.git
cd sys_mind

# 2. Create a virtual environment
python -m venv venv

# 3. Activate the virtual environment
.\venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Install and start Ollama, then pull the default model
ollama pull phi3:mini

# 6. Launch SysMind
python app.py
```

### Autostart on Boot (Optional)

Run the included installer to make SysMind start automatically when Windows boots:

```powershell
# Option 1: Double-click Install_Autostart.bat
# Option 2: Run from terminal
.\Install_Autostart.bat
```

This creates a Start Menu shortcut that launches SysMind on login.

---

## 🧪 Configuration

### Changing the LLM Model

SysMind defaults to `phi3:mini` for low-RAM compatibility. To use a different model:

1. Pull the model: `ollama pull <model_name>`
2. The system auto-detects the active model via `ollama_health.py`

### RAM Tuning

SysMind automatically adjusts LLM parameters based on available RAM:

| Free RAM | `num_ctx` | `num_predict` | `num_thread` |
|----------|-----------|---------------|--------------|
| ≥ 4 GB | 2048 | 512 | 2 |
| ≥ 2 GB | 1024 | 256 | 1 |
| < 2 GB | 512 | 192 | 1 |
| Retry | 256 | 128 | 1 |

---

## 🧵 Background Threads

All background services run as daemon threads and are fault-tolerant:

| Thread | Interval | Purpose |
|--------|----------|---------|
| `metrics-writer` | 5 seconds | Collects system metrics → writes to `metrics.db` |
| `anomaly-detector` | 30 seconds | Checks CPU/RAM/disk thresholds → sends alerts |
| `reminder-scheduler` | 60 seconds | Checks due reminders → fires toast notifications |
| `ollama-keeper` | Continuous | Ensures Ollama process stays running |
| `ai-news-watcher` | 4 hours | Fetches latest AI industry news from RSS feeds |
| `weekly-digest` | 7 days | Generates weekly system + industry digest |

---

## 🗄️ Database Schemas

### `metrics.db` — System Metrics Time Series

```sql
CREATE TABLE metrics (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp  TEXT NOT NULL,        -- ISO 8601
    cpu_percent    REAL,
    ram_percent    REAL,
    disk_percent   REAL,
    net_sent       REAL,             -- bytes/sec
    net_recv       REAL              -- bytes/sec
);
```

### `chat_history.db` — PA Conversation Log

```sql
CREATE TABLE chat (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp  TEXT NOT NULL,
    role       TEXT NOT NULL,        -- 'user' | 'assistant'
    message    TEXT NOT NULL
);
```

### `ai_industry.db` — AI News & Industry Data

Stores fetched RSS entries with deduplication for the Growth Terminal.

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.10+ |
| **UI Framework** | CustomTkinter (dark theme) |
| **Local LLM** | Ollama + phi3:mini |
| **LLM Framework** | LangChain (ConversationChain + BufferWindowMemory) |
| **System Monitoring** | psutil |
| **Database** | SQLite3 |
| **Charts** | Matplotlib (FigureCanvasTkAgg) |
| **Notifications** | plyer + win10toast (fallback) |
| **Scheduling** | schedule (Python) |
| **System Tray** | pystray + Pillow |
| **News Feeds** | stdlib xml.etree (RSS parsing) |

---

## 🗺️ Roadmap

- [ ] Linux and macOS support
- [ ] GPU temperature monitoring (NVIDIA SMI integration)
- [ ] Plugin system for custom collectors
- [ ] Multi-model support (switch between Ollama models)
- [ ] Voice input/output (Whisper + TTS)
- [ ] Web dashboard (Flask/FastAPI companion)
- [ ] Docker deployment option

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Anirudh** — [@anirudh1937](https://github.com/anirudh1937)

---

<p align="center">
  <strong>Built with 🧡 and Python — because your laptop deserves an AI brain.</strong>
</p>
