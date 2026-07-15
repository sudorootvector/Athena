from __future__ import annotations

import asyncio
import logging
import subprocess
from typing import Any

from jarvis.agents.base import BaseAgent

logger = logging.getLogger("jarvis.agents")

BROWSER_COMMANDS = {
    "firefox": "firefox",
    "chrome": "google-chrome-stable",
    "chromium": "chromium",
    "brave": "brave-browser",
    "vscode": "code",
    "code": "code",
    "terminal": "gnome-terminal",
    "files": "nautilus",
    "nautilus": "nautilus",
    "calculator": "gnome-calculator",
    "settings": "gnome-control-center",
    "discord": "discord",
    "spotify": "spotify",
    "slack": "slack",
    "thunderbird": "thunderbird",
    "libreoffice": "libreoffice",
    "gimp": "gimp",
    "vlc": "vlc",
}


class BrowserAgent(BaseAgent):
    name = "browser"
    description = "Opens applications and browsers"

    async def open_application(self, app_name: str) -> dict[str, Any]:
        app_name_lower = app_name.strip().lower()

        if app_name_lower in BROWSER_COMMANDS:
            command = BROWSER_COMMANDS[app_name_lower]
        else:
            command = app_name_lower

        try:
            process = await asyncio.create_subprocess_exec(
                *command.split(),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await process.wait()
            return {
                "success": True,
                "message": f"Opened {app_name}",
                "command": command,
            }
        except FileNotFoundError:
            logger.warning("Application not found: %s", command)
            return {
                "success": False,
                "error": f"Application '{app_name}' not found. Try installing it first.",
            }
        except Exception as e:
            logger.error("Failed to open %s: %s", app_name, e)
            return {"success": False, "error": str(e)}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        app_name = kwargs.get("app_name", kwargs.get("input", ""))
        if not app_name:
            return {"error": "No application specified"}
        return await self.open_application(app_name)

    def get_capabilities(self) -> list[str]:
        return ["open", "launch", "browser", "application"]
