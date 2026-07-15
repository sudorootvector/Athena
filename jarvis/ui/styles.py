from __future__ import annotations

from rich.style import Style
from rich.color import Color
from rich.text import Text
from rich.table import Table
from rich.panel import Panel
from rich.console import Console

COLORS = {
    "primary": "cyan",
    "secondary": "blue",
    "success": "green",
    "warning": "yellow",
    "error": "red",
    "info": "cyan",
    "muted": "bright_black",
    "accent": "magenta",
    "highlight": "bright_cyan",
    "jarvis_blue": "#00BFFF",
    "jarvis_cyan": "#00FFFF",
    "terminal_green": "#00FF00",
    "hacker_green": "#33FF33",
    "dark_bg": "#0A0A0A",
    "surface": "#1A1A2E",
    "border": "#2D2D44",
}

ICONS = {
    "jarvis": "🤖",
    "user": "👤",
    "brain": "🧠",
    "agent": "⚙️",
    "calendar": "📅",
    "email": "📧",
    "search": "🔍",
    "weather": "🌤️",
    "news": "📰",
    "file": "📁",
    "shell": "💻",
    "time": "⏰",
    "music": "🎵",
    "reminder": "⏱️",
    "system": "🖥️",
    "calculator": "🔢",
    "browser": "🌐",
    "thinking": "💭",
    "warning": "⚠️",
    "error": "❌",
    "success": "✅",
    "microphone": "🎤",
    "speaker": "🔊",
    "wifi": "📶",
    "database": "🗄️",
    "settings": "⚙️",
    "power": "🔌",
    "memory": "💾",
    "cpu": "⚡",
    "disk": "💿",
}

JARVIS_STYLES = {
    "default": Style(color="bright_cyan", bold=True),
    "jarvis_name": Style(color="#00BFFF", bold=True),
    "user_name": Style(color="#00FF00", bold=True),
    "system": Style(color="#FF4444", bold=True),
    "success": Style(color="green"),
    "warning": Style(color="yellow"),
    "error": Style(color="red", bold=True),
    "info": Style(color="cyan"),
    "dim": Style(color="bright_black"),
    "highlight": Style(color="bright_cyan", bold=True),
    "code": Style(color="#FFA500"),
    "link": Style(color="#00BFFF", underline=True),
}

console = Console()
error_console = Console(stderr=True)
