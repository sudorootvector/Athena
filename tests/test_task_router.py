from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from jarvis.core.task_router import TaskRouter
from jarvis.tools.tool_registry import ToolRegistry


@pytest.fixture
def router() -> TaskRouter:
    registry = ToolRegistry()
    return TaskRouter(registry)


@pytest.mark.asyncio
async def test_route_empty_task(router: TaskRouter) -> None:
    result = await router.route({"tool": "", "args": {}})
    assert result["success"] is True


@pytest.mark.asyncio
async def test_route_none_tool(router: TaskRouter) -> None:
    result = await router.route({"tool": "none", "args": {}})
    assert result["success"] is True


@pytest.mark.asyncio
async def test_route_unknown_tool(router: TaskRouter) -> None:
    result = await router.route({"tool": "nonexistent", "args": {}})
    assert result["success"] is False


@pytest.mark.asyncio
async def test_route_multiple(router: TaskRouter) -> None:
    tasks = [
        {"tool": "", "args": {}},
        {"tool": "nonexistent", "args": {}},
    ]
    results = await router.route_multiple(tasks)
    assert len(results) == 2
