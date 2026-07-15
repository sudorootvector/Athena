from __future__ import annotations

import logging
from typing import Any, Optional

from jarvis.tools.tool_registry import ToolRegistry

logger = logging.getLogger("jarvis.core")


class TaskRouter:
    def __init__(self, tool_registry: ToolRegistry) -> None:
        self.tool_registry = tool_registry

    async def route(self, task: dict[str, Any]) -> dict[str, Any]:
        tool_name = task.get("tool", "")
        args = task.get("args", {})

        if not tool_name or tool_name == "none":
            return {"success": True, "result": {}, "tool": tool_name}

        tool = self.tool_registry.get(tool_name)
        if not tool:
            logger.warning("Unknown tool requested: %s", tool_name)
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}",
                "tool": tool_name,
            }

        try:
            result = await self.tool_registry.execute(tool_name, **args)
            return {
                "success": result.get("success", False),
                "result": result.get("result", {}),
                "error": result.get("error"),
                "tool": tool_name,
            }
        except Exception as e:
            logger.exception("Task routing failed for tool: %s", tool_name)
            return {
                "success": False,
                "error": str(e),
                "tool": tool_name,
            }

    async def route_multiple(
        self, tasks: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        results = []
        for task in tasks:
            result = await self.route(task)
            results.append(result)
            if not result.get("success"):
                logger.warning("Task failed: %s - %s", task.get("tool"), result.get("error"))
        return results
