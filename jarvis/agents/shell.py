from __future__ import annotations

import asyncio
import logging
from typing import Any

from jarvis.agents.base import BaseAgent
from jarvis.utils.validators import validate_command

logger = logging.getLogger("jarvis.agents")

DESTRUCTIVE_KEYWORDS = [
    "rm -rf", "mkfs", "dd ", "format", "fdisk", "parted",
    "shutdown", "reboot", "poweroff", "halt",
    "killall", "pkill", "pamac remove", "pacman -R",
    "sudo", "chmod 777", "chown",
]


class ShellAgent(BaseAgent):
    name = "shell"
    description = "Executes shell commands"

    async def run_command(
        self,
        command: str,
        timeout: int = 30,
    ) -> dict[str, Any]:
        is_safe, reason = validate_command(command)
        if not is_safe:
            return {
                "success": False,
                "error": f"Command blocked: {reason}",
                "command": command,
            }

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                shell=True,
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(), timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return {
                    "success": False,
                    "error": f"Command timed out after {timeout}s",
                    "command": command,
                }

            output = stdout.decode("utf-8", errors="replace").strip()
            error = stderr.decode("utf-8", errors="replace").strip()

            return {
                "success": process.returncode == 0,
                "output": output,
                "error": error if error else None,
                "return_code": process.returncode,
                "command": command,
            }
        except Exception as e:
            logger.error("Shell command failed: %s", e)
            return {"success": False, "error": str(e), "command": command}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        command = kwargs.get("command", kwargs.get("input", ""))
        timeout = kwargs.get("timeout", 30)
        if not command:
            return {"error": "No command specified"}
        return await self.run_command(command, timeout)

    def get_capabilities(self) -> list[str]:
        return ["shell", "command", "terminal", "system"]
