# JARVIS - Lightweight AI Assistant for Arch Linux

A production-ready, modular AI assistant that runs locally on Arch Linux while using Groq (LLaMA/Mixtral) for intelligence. Designed for low-spec hardware (Intel i3 2nd Gen, 4GB RAM).

## Quick Install

```bash
git clone https://github.com/yourusername/jarvis.git
cd jarvis
chmod +x install.sh
./install.sh
```

## Quick Start

1. Edit `.env` with your API keys:
   - `GROQ_API_KEY` - Get from [Groq Console](https://console.groq.com/keys)
   - `GOOGLE_CLIENT_ID` & `GOOGLE_CLIENT_SECRET` - For Gmail/Calendar ([Google Cloud Console](https://console.cloud.google.com/))

2. Run:
```bash
source ~/.bashrc
jarvis
```

3. Authenticate Google (for email/calendar):
```
/auth google
```

## Requirements

- Python 3.10+
- Arch Linux (optimized for GNOME/Wayland)
- PortAudio (for voice input)
- PulseAudio or PipeWire (for audio)

## Features

### System Monitoring
- CPU temperature, load, cores
- Memory and swap usage
- Disk usage
- GPU information
- Process monitoring
- Package update status
- Network information

### Google Integration
- Gmail: Read, send, draft, reply
- Calendar: View, create, update, delete events
- OAuth authentication stored locally

### Web & Search
- Live web search via DuckDuckGo
- Weather information
- News fetching
- Cached results

### Voice Modes
- **Text mode** - Type commands (default, fastest)
- **Voice mode** - Always-listening microphone
- **Wake word mode** - Say "Jarvis" to activate

### Memory System
- Short-term memory (conversation context)
- Long-term memory (facts, preferences)
- Conversation history in SQLite
- Searchable memory

### File Management
- List, search, read files
- File info and metadata

## Commands

| Command | Description |
|---------|-------------|
| `/voice` | Toggle voice mode |
| `/text` | Switch to text mode |
| `/mode wake` | Wake word mode |
| `/session new` | New conversation |
| `/session list` | List sessions |
| `/auth google` | Google OAuth |
| `/model <name>` | Change AI model |
| `/help` | Show help |
| `/clear` | Clear screen |
| `/exit` | Quit |

## Project Structure

```
jarvis/
├── main.py                 # Entry point
├── config/                 # Settings & constants
├── core/                   # Master agent, planner, router
├── agents/                 # 14 specialized agents
├── voice/                  # STT, TTS, VAD, wake word
├── google/                 # OAuth, Gmail, Calendar
├── tools/                  # Tool registry & definitions
├── database/               # SQLite connection & models
├── memory/                 # Short-term, long-term, conversation
├── ui/                     # Rich terminal interface
├── utils/                  # Logging, validation, helpers
├── tests/                  # Unit & integration tests
├── logs/                   # Rotating log files
├── docs/                   # Documentation
└── assets/                 # Icons and resources
```

## Architecture

```
User Input → Master Agent
                ↓
           Planner Agent
                ↓
          Task Router
                ↓
    ┌───────┬──┼──┬───────┐
    │       │  │  │       │
  Calendar Gmail Web  Shell ...
    │       │  │  │       │
    └───────┴──┼──┴───────┘
                ↓
         Memory (SQLite)
                ↓
     Response Generator
                ↓
         Terminal Output
```

## Performance

- Idle RAM: < 250 MB
- Startup time: < 2 seconds
- Async Python with lazy loading
- Lightweight SQLite database
- No Docker, No Kubernetes, No Electron

## Configuration

See `.env.example` for all configuration options.

## Troubleshooting

See [docs/troubleshooting.md](docs/troubleshooting.md) for common issues.

## License

MIT
