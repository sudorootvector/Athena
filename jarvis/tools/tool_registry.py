from __future__ import annotations

import logging
from typing import Any, Callable, Optional

logger = logging.getLogger("jarvis.tools")


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, dict[str, Any]] = {}

    def register(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        parameters: dict[str, Any],
        requires_confirmation: bool = False,
    ) -> None:
        self._tools[name] = {
            "name": name,
            "description": description,
            "handler": handler,
            "parameters": parameters,
            "requires_confirmation": requires_confirmation,
        }
        logger.debug("Registered tool: %s", name)

    def get(self, name: str) -> Optional[dict[str, Any]]:
        return self._tools.get(name)

    def get_handler(self, name: str) -> Optional[Callable[..., Any]]:
        tool = self._tools.get(name)
        return tool["handler"] if tool else None

    def get_all(self) -> list[dict[str, Any]]:
        return [
            {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["parameters"],
            }
            for t in self._tools.values()
        ]

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def requires_confirmation(self, name: str) -> bool:
        tool = self._tools.get(name)
        return tool["requires_confirmation"] if tool else False

    async def execute(
        self, name: str, **kwargs: Any
    ) -> dict[str, Any]:
        tool = self._tools.get(name)
        if not tool:
            return {"success": False, "error": f"Tool '{name}' not found"}
        try:
            handler = tool["handler"]
            if handler is None:
                return {"success": False, "error": f"Tool '{name}' has no handler"}

            param_props = tool.get("parameters", {}).get("properties", {})
            filtered_kwargs = {
                k: v for k, v in kwargs.items() if k in param_props
            }
            if not filtered_kwargs and kwargs:
                filtered_kwargs = kwargs

            result = await handler(**filtered_kwargs)
            return {"success": True, "result": result}
        except Exception as e:
            logger.exception("Tool '%s' execution failed", name)
            return {"success": False, "error": str(e)}

    def unregister(self, name: str) -> None:
        self._tools.pop(name, None)
        logger.debug("Unregistered tool: %s", name)

    def clear(self) -> None:
        self._tools.clear()
