from __future__ import annotations

import time
from typing import Any, Optional

from rich.console import Console, Group
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text

from jarvis.ui.components import UIComponents
from jarvis.ui.styles import COLORS, JARVIS_STYLES


class ResponseRenderer:
    def __init__(self, console: Optional[Console] = None) -> None:
        self.console = console or Console()
        self.components = UIComponents(self.console)
        self._live: Optional[Live] = None

    def display_welcome(self) -> None:
        welcome_text = """
# ╔═══════════════════════════════════════╗
# ║          JARVIS v1.0.0               ║
# ║  Lightweight AI Assistant for Arch    ║
# ╚═══════════════════════════════════════╝

**Available Commands:**
- Type naturally to chat with JARVIS
- `/voice` - Toggle voice mode
- `/mode [text|voice|wake]` - Change input mode
- `/session new` - Start new conversation
- `/session list` - List conversations
- `/auth google` - Authenticate Google
- `/help` - Show this help
- `/exit` or `Ctrl+C` - Quit

**Example queries:**
- "What's on my calendar tomorrow?"
- "Read my emails"
- "Open Firefox"
- "How much RAM am I using?"
- "Search GitHub for JARVIS"
- "Set a reminder for 5pm"
"""
        self.console.print(Markdown(welcome_text))
        self.console.print()

    def display_user_input(self, text: str) -> None:
        panel = self.components.make_user_message(text)
        self.console.print(panel)

    def display_response(self, text: str, agent_name: str = "JARVIS") -> None:
        md = Markdown(text)
        panel = Panel(
            md,
            title=agent_name,
            title_align="left",
            border_style="cyan",
            padding=(0, 1),
        )
        self.console.print(panel)

    def display_streaming_response(
        self, tokens: list[str], agent_name: str = "JARVIS"
    ) -> str:
        full_text = ""

        with Live(refresh_per_second=15, console=self.console) as live:
            for token in tokens:
                full_text += token
                md = Markdown(full_text + " ▌")
                panel = Panel(
                    md,
                    title=agent_name,
                    title_align="left",
                    border_style="cyan",
                    padding=(0, 1),
                )
                live.update(panel)
                time.sleep(0.02)
            live.update(
                Panel(
                    Markdown(full_text),
                    title=agent_name,
                    title_align="left",
                    border_style="cyan",
                    padding=(0, 1),
                )
            )

        return full_text

    def display_spinner(self, message: str = "Processing...") -> None:
        self.console.print(f"  {message}...", style=JARVIS_STYLES["dim"])

    def display_agent_activity(self, agent_name: str, status: str = "active") -> None:
        panel = self.components.make_agent_indicator(agent_name, status)
        self.console.print(panel)

    def display_confirmation(self, preview: str) -> None:
        panel = Panel(
            Text(f"\n{preview}\n", style=JARVIS_STYLES["warning"]),
            title="Confirmation Required",
            border_style="yellow",
            padding=(1, 2),
        )
        self.console.print(panel)

    def display_error(self, message: str) -> None:
        panel = self.components.make_error_panel(message)
        self.console.print(panel)

    def display_success(self, message: str) -> None:
        panel = Panel(
            Text(f"  {message}", style=JARVIS_STYLES["success"]),
            border_style="green",
            padding=(0, 1),
        )
        self.console.print(panel)

    def display_info(self, message: str) -> None:
        panel = self.components.make_system_message(message, "info")
        self.console.print(panel)

    def display_table(
        self, data: list[dict[str, Any]], title: str = ""
    ) -> None:
        table = self.components.make_table(data, title)
        self.console.print(table)

    def display_status_bar(
        self,
        mode: str = "text",
        model: str = "gemini-2.0-flash",
        session_id: str = "",
        tokens: int = 0,
    ) -> None:
        panel = self.components.make_status_bar(mode, model, session_id, tokens)
        self.console.print(panel)

    def display_divider(self) -> None:
        self.console.rule(style=COLORS["border"])

    def clear(self) -> None:
        self.console.clear()

    def print(self, *args: Any, **kwargs: Any) -> None:
        self.console.print(*args, **kwargs)
