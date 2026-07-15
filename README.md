<div align="center">
  <img src="https://img.shields.io/badge/Arch_Linux-1793D1?style=for-the-badge&logo=arch-linux&logoColor=white" alt="Arch">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Groq-LLaMA_3.1-00A67E?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNOCAwQzMuNTggMCAwIDMuNTggMCA4czMuNTggOCA4IDggOC0zLjU4IDgtOC0zLjU4LTgtOC04eiIgZmlsbD0id2hpdGUiLz48L3N2Zz4=" alt="Groq">
  <img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="License">
</div>

<h1 align="center">⚡ JARVIS</h1>
<p align="center">
  <strong>Lightweight AI Assistant for Arch Linux</strong><br>
  Powered by Groq — runs on hardware as old as an Intel i3 2nd Gen with 4GB RAM.
</p>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-quick-install">Install</a> •
  <a href="#-usage">Usage</a> •
  <a href="#-architecture">Architecture</a> •
  <a href="#-commands">Commands</a>
</p>

---

## ✨ Features

<table>
<tr>
<td width="50%">

**🖥️ System Monitoring**
- CPU temp, load, cores
- Memory & swap usage
- Disk usage & GPU info
- Process monitoring
- Package update status

</td>
<td width="50%">

**🌐 Web & Search**
- Live search (DuckDuckGo)
- Weather forecasts
- News fetching
- Cached results

</td>
</tr>
<tr>
<td width="50%">

**📧 Google Integration**
- Gmail: read, send, draft, reply
- Calendar: CRUD operations
- Local OAuth storage

</td>
<td width="50%">

**🧠 Memory System**
- Short-term conversation context
- Long-term facts & preferences
- SQLite-backed history
- Searchable memory

</td>
</tr>
<tr>
<td width="50%">

**🎤 Voice Modes**
- Text mode (default, fastest)
- Voice mode (always-listening)
- Wake word mode ("Jarvis")

</td>
<td width="50%">

**📁 File Management**
- List & search files
- Read file contents
- File metadata

</td>
</tr>
</table>

---

## 🚀 Quick Install

```bash
git clone https://github.com/sudorootvector/Athena.git
cd Athena
chmod +x install.sh
./install.sh
```

## ⚙️ Setup

Edit `.env` with your API keys:

| Key | Where to get it |
|-----|----------------|
| `GROQ_API_KEY` | [Groq Console](https://console.groq.com/keys) |
| `GOOGLE_CLIENT_ID` & `GOOGLE_CLIENT_SECRET` | [Google Cloud Console](https://console.cloud.google.com/) |

Then run:

```bash
jarvis
# or
python main.py
```

Authenticate Google for email/calendar:

```
/auth google
```

---

## 🎮 Usage

### Voice Modes

```
jarvis           →  Text mode (default)
jarvis --voice   →  Voice mode (always listening)
jarvis --wake    →  Wake word mode ("Hey Jarvis")
```

### Example Queries

```
"What's my CPU temperature?"
"Send an email to mom"
"Check my calendar for tomorrow"
"How much RAM am I using?"
"Search for latest AI news"
```

---

## 🧠 Architecture

```
  ┌──────────┐
  │  User     │  Input (text / voice)
  └────┬─────┘
       ↓
  ┌──────────┐
  │  Master   │  Groq LLaMA 3.1-8B
  │  Agent    │  Tool orchestration
  └────┬─────┘
       ↓
  ┌──────────┐
  │  Planner  │  Route → execute → respond
  └────┬─────┘
       ↓
  ┌──────┼──────────────────────────────────┐
  │      │            │            │         │
  ▼      ▼            ▼            ▼         ▼
┌────┐ ┌────┐ ┌────────┐ ┌────────┐ ┌──────────┐
│Sys │ │Web │ │Google  │ │Shell   │ │File/Calc │
│Mon │ │    │ │Calendar│ │        │ │... (14)  │
└────┘ └────┘ └────────┘ └────────┘ └──────────┘
  │      │            │            │         │
  └──────┴────────────┴────────────┴─────────┘
                      ↓
              ┌──────────────┐
              │  SQLite      │  Memory (short/long-term)
              │  Conversation│  History & cache
              └──────┬───────┘
                     ↓
              ┌──────────────┐
              │  Terminal UI  │  Rich output
              └──────────────┘
```

---

## ⌨️ Commands

| Command | Action |
|---------|--------|
| `/voice` | Toggle voice mode |
| `/text` | Switch to text mode |
| `/mode wake` | Enable wake word |
| `/session new` | New conversation |
| `/session list` | List sessions |
| `/auth google` | Google OAuth login |
| `/model <name>` | Change AI model |
| `/help` | Show help |
| `/clear` | Clear screen |
| `/exit` | Quit |

---

## 📁 Project Structure

```
athena/
├── main.py                 Entry point
├── config/                 Settings & constants
├── core/                   Master agent, planner, router
├── agents/                 14 specialized agents
├── voice/                  STT, TTS, VAD, wake word
├── google/                 OAuth, Gmail, Calendar
├── tools/                  Tool registry & definitions
├── database/               SQLite connection & models
├── memory/                 Short-term, long-term, conversation
├── ui/                     Rich terminal interface
├── utils/                  Logging, validation, helpers
├── tests/                  Unit & integration tests (48 ✅)
├── docs/                   Documentation
└── assets/                 Icons and resources
```

## 💻 Requirements

- **Python** 3.10+
- **Arch Linux** (optimized for GNOME / Wayland)
- **PortAudio** — for voice input
- **PulseAudio** or **PipeWire** — for audio

## ⚡ Performance

- Idle RAM: **< 250 MB**
- Startup: **< 2 seconds**
- Async Python with lazy loading
- Lightweight SQLite (no Docker, no Kubernetes, no Electron)

---

## 📄 License

MIT — see [LICENSE](LICENSE).
