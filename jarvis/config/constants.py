from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
AGENTS_DIR = PROJECT_ROOT / "agents"
VOICE_DIR = PROJECT_ROOT / "voice"
TOOLS_DIR = PROJECT_ROOT / "tools"
DATABASE_DIR = PROJECT_ROOT / "database"
UI_DIR = PROJECT_ROOT / "ui"
MEMORY_DIR = PROJECT_ROOT / "memory"
UTILS_DIR = PROJECT_ROOT / "utils"
TESTS_DIR = PROJECT_ROOT / "tests"
LOGS_DIR = PROJECT_ROOT / "logs"
ASSETS_DIR = PROJECT_ROOT / "assets"
DOCS_DIR = PROJECT_ROOT / "docs"

DEFAULT_DATABASE_PATH = PROJECT_ROOT / "data" / "jarvis.db"
DEFAULT_LOG_PATH = LOGS_DIR / "jarvis.log"

DEFAULT_OLLAMA_HOST = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "qwen2.5-coder:7b"

APP_NAME = "JARVIS"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Lightweight Agentic AI Assistant for Arch Linux"

WAKE_WORD = "jarvis"
AUDIO_SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1
AUDIO_DTYPE = "int16"
RECORD_TIMEOUT = 10.0
SILENCE_DURATION = 1.5

CACHE_TTL = 300
MAX_SHORT_TERM_MEMORY = 100
MAX_CONVERSATION_HISTORY = 50

CONFIRMATION_REQUIRED_ACTIONS = [
    "send_email",
    "delete_email",
    "create_calendar_event",
    "update_calendar_event",
    "delete_calendar_event",
    "shutdown",
    "reboot",
    "remove_package",
    "format_disk",
    "delete_file",
    "sudo_command",
]

API_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 1.0

SYSTEM_PROMPT = """You are JARVIS, a lightweight agentic AI assistant for Arch Linux.
You are helpful, concise, and efficient. You route tasks to specialized agents.
You can access the internet, manage files, monitor the system, and more.
Always verify information before providing it. Never hallucinate data.
For destructive actions, always ask for confirmation first.
Be conversational but efficient - avoid unnecessary verbosity.
Current platform: Arch Linux / GNOME (Wayland)
"""
