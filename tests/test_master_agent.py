from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from jarvis.core.master_agent import MasterAgent
from jarvis.memory.conversation import ConversationMemory
from jarvis.memory.short_term import ShortTermMemory
from jarvis.ui.renderer import ResponseRenderer


@pytest.fixture
def master_agent(mock_db) -> MasterAgent:
    conv_memory = ConversationMemory(mock_db)
    short_memory = ShortTermMemory()
    renderer = ResponseRenderer()
    agent = MasterAgent(conv_memory, short_memory, renderer)
    agent.client = MagicMock()
    agent._initialized = True
    return agent


def _make_response(content: str) -> MagicMock:
    mock_choice = MagicMock()
    mock_message = MagicMock()
    mock_message.content = content
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    return mock_response


@pytest.mark.asyncio
async def test_process_input_empty(master_agent: MasterAgent) -> None:
    response = await master_agent.process_input("")
    assert response == "I didn't catch that. Could you repeat?"


@pytest.mark.asyncio
async def test_process_input_basic(master_agent: MasterAgent) -> None:
    master_agent.client.chat.completions.create.return_value = _make_response(
        "Hello! How can I help you today?"
    )
    response = await master_agent.process_input("Hello")
    assert "Hello" in response


@pytest.mark.asyncio
async def test_process_input_with_tool_call(master_agent: MasterAgent) -> None:
    tool_response = _make_response(
        '```tool\n{"name": "get_current_time", "arguments": {}}\n```\n'
    )

    final_response = _make_response(
        "The current time is 3:00 PM."
    )

    master_agent.client.chat.completions.create.side_effect = [
        tool_response,
        final_response,
    ]

    response = await master_agent.process_input("What time is it?")
    assert response is not None


@pytest.mark.asyncio
async def test_parse_tool_calls(master_agent: MasterAgent) -> None:
    content = 'Some text\n```tool\n{"name": "test_func", "arguments": {"arg1": "val1"}}\n```\nmore text'
    calls = master_agent._parse_tool_calls(content)
    assert len(calls) == 1
    assert calls[0]["name"] == "test_func"
    assert calls[0]["arguments"]["arg1"] == "val1"


@pytest.mark.asyncio
async def test_strip_tool_blocks(master_agent: MasterAgent) -> None:
    content = 'Hello\n```tool\n{"name": "test"}\n```\nWorld'
    cleaned = master_agent._strip_tool_blocks(content)
    assert "Hello" in cleaned
    assert "World" in cleaned
    assert "```tool" not in cleaned


@pytest.mark.asyncio
async def test_cleanup(master_agent: MasterAgent) -> None:
    await master_agent.cleanup()
