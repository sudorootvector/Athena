from __future__ import annotations

from typing import Any, Optional

from rich.align import Align
from rich.console import Console, Group, RenderableType
from rich.layout import Layout
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.style import Style
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from jarvis.ui.styles import COLORS, JARVIS_STYLES


class UIComponents:
    def __init__(self, console: Console) -> None:
        self.console = console

    def make_header(self) -> Panel:
        title = Text()
        title.append("╔═══ JARVIS ", style=JARVIS_STYLES["jarvis_name"])
        title.append("v1.0.0", style="bright_black")
        title.append(" ═══╗", style=JARVIS_STYLES["jarvis_name"])
        return Panel(
            Align.center(title),
            style=Style(color=COLORS["border"]),
            border_style=COLORS["border"],
        )

    def make_user_message(self, content: str) -> Panel:
        text = Text()
        text.append("  ", style=JARVIS_STYLES["dim"])
        text.append(content, style=JARVIS_STYLES["user_name"])
        return Panel(
            text,
            title="You",
            title_align="left",
            border_style="green",
            padding=(0, 1),
        )

    def make_jarvis_message(self, content: str) -> Panel:
        md = Markdown(content)
        return Panel(
            md,
            title="JARVIS",
            title_align="left",
            border_style="cyan",
            padding=(0, 1),
        )

    def make_agent_indicator(self, agent_name: str, status: str = "active") -> Panel:
        status_color = COLORS.get(status, COLORS["info"])
        text = Text()
        text.append(f" {agent_name} ", style=Style(color=status_color, bold=True))
        text.append(f"[{status}]", style=JARVIS_STYLES["dim"])
        return Panel(
            text,
            border_style=COLORS["border"],
            padding=(0, 1),
        )

    def make_spinner(self, message: str = "Processing...") -> Progress:
        progress = Progress(
            SpinnerColumn(spinner_name="dots"),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        )
        progress.add_task(message, total=None)
        return progress

    def make_table(self, data: list[dict[str, Any]], title: str = "") -> Table:
        if not data:
            return Table(title=title or "No Data")

        table = Table(title=title, border_style=COLORS["border"], header_style="bold cyan")
        for key in data[0].keys():
            table.add_column(key.replace("_", " ").title())

        for row in data:
            table.add_row(*[str(v) for v in row.values()])

        return table

    def make_system_message(self, message: str, style: str = "info") -> Panel:
        style_map = {
            "info": "cyan",
            "warning": "yellow",
            "error": "red",
            "success": "green",
        }
        border = style_map.get(style, "cyan")
        return Panel(
            Text(message, style=JARVIS_STYLES.get(style, JARVIS_STYLES["info"])),
            border_style=border,
            padding=(0, 1),
        )

    def make_status_bar(
        self,
        mode: str = "text",
        model: str = "llama-3.3-70b",
        session_id: str = "",
        tokens: int = 0,
    ) -> Panel:
        components = []
        components.append(Text("Mode: ", style=JARVIS_STYLES["dim"]))
        components.append(Text(mode, style=JARVIS_STYLES["highlight"]))
        components.append(Text(" | Model: ", style=JARVIS_STYLES["dim"]))
        components.append(Text(model, style=JARVIS_STYLES["info"]))
        if tokens:
            components.append(Text(f" | Tokens: ", style=JARVIS_STYLES["dim"]))
            components.append(Text(str(tokens), style=JARVIS_STYLES["info"]))
        if session_id:
            sid = session_id[:8]
            components.append(Text(f" | Session: ", style=JARVIS_STYLES["dim"]))
            components.append(Text(sid, style=JARVIS_STYLES["muted"]))

        return Panel(
            Group(*components),
            border_style=COLORS["border"],
            padding=(0, 1),
        )

    def make_error_panel(self, error_message: str) -> Panel:
        return Panel(
            Text(f"Error: {error_message}", style=JARVIS_STYLES["error"]),
            title="Error",
            border_style="red",
        )

    def render_markdown(self, content: str) -> None:
        md = Markdown(content)
        self.console.print(md)

    def render_code(self, code: str, language: str = "python") -> None:
        syntax = Syntax(code, language, theme="monokai", line_numbers=True)
        self.console.print(syntax)

    def typing_animation(self, text: str, delay: float = 0.02) -> None:
        for char in text:
            self.console.print(char, end="", style=JARVIS_STYLES["info"])
            import time
            time.sleep(delay)
        self.console.print()
