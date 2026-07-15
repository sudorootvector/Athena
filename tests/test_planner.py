from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from jarvis.core.planner import Planner


@pytest.mark.asyncio
async def test_fallback_plan() -> None:
    planner = Planner()
    plan = planner._fallback_plan("Hello")
    assert len(plan) == 1
    assert plan[0]["tool"] == "conversation"


@pytest.mark.asyncio
async def test_plan_empty_input() -> None:
    planner = Planner()
    planner.client = MagicMock()
    mock_choice = MagicMock()
    mock_message = MagicMock()
    mock_message.content = json.dumps([{"tool": "none", "args": {}, "description": "No tools needed"}])
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    planner.client.chat.completions.create.return_value = mock_response

    plan = await planner.plan("")
    assert len(plan) >= 1
