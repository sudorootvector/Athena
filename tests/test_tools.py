from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from jarvis.tools.tool_registry import ToolRegistry


@pytest.fixture
def registry() -> ToolRegistry:
    return ToolRegistry()


def test_register_and_get(registry: ToolRegistry) -> None:
    async def handler(**kwargs):
        return {"result": "ok"}

    registry.register(
        "test_tool",
        "A test tool",
        handler,
        {"type": "object", "properties": {}},
    )
    tool = registry.get("test_tool")
    assert tool is not None
    assert tool["name"] == "test_tool"


def test_get_nonexistent(registry: ToolRegistry) -> None:
    tool = registry.get("nonexistent")
    assert tool is None


def test_list_tools(registry: ToolRegistry) -> None:
    async def handler(**kwargs):
        return {"result": "ok"}

    registry.register("tool1", "desc", handler, {})
    registry.register("tool2", "desc", handler, {})
    tools = registry.list_tools()
    assert len(tools) == 2


def test_requires_confirmation(registry: ToolRegistry) -> None:
    async def handler(**kwargs):
        return {"result": "ok"}

    registry.register("safe", "safe tool", handler, {}, requires_confirmation=False)
    registry.register("dangerous", "dangerous tool", handler, {}, requires_confirmation=True)

    assert registry.requires_confirmation("safe") is False
    assert registry.requires_confirmation("dangerous") is True


@pytest.mark.asyncio
async def test_execute(registry: ToolRegistry) -> None:
    async def handler(**kwargs):
        return {"result": kwargs.get("value", "ok")}

    registry.register("echo", "echo tool", handler, {"type": "object", "properties": {"value": {"type": "string"}}})

    result = await registry.execute("echo", value="hello")
    assert result["success"] is True
    assert result["result"]["result"] == "hello"


@pytest.mark.asyncio
async def test_execute_not_found(registry: ToolRegistry) -> None:
    result = await registry.execute("nonexistent")
    assert result["success"] is False


def test_unregister(registry: ToolRegistry) -> None:
    async def handler(**kwargs):
        return {}

    registry.register("temp", "temp tool", handler, {})
    assert "temp" in registry.list_tools()
    registry.unregister("temp")
    assert "temp" not in registry.list_tools()


def test_clear(registry: ToolRegistry) -> None:
    async def handler(**kwargs):
        return {}

    registry.register("a", "a", handler, {})
    registry.register("b", "b", handler, {})
    registry.clear()
    assert len(registry.list_tools()) == 0
