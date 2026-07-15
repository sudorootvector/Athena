from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from jarvis.agents.calendar import CalendarAgent
from jarvis.agents.calculation import CalculationAgent
from jarvis.agents.time_agent import TimeAgent
from jarvis.agents.weather import WeatherAgent
from jarvis.agents.system_monitor import SystemMonitorAgent
from jarvis.agents.calendar import CalendarAgent


@pytest.mark.asyncio
async def test_calculation_agent_add() -> None:
    agent = CalculationAgent()
    result = await agent.calculate("2 + 2")
    assert result["success"] is True
    assert result["result"] == 4


@pytest.mark.asyncio
async def test_calculation_agent_complex() -> None:
    agent = CalculationAgent()
    result = await agent.calculate("(10 + 5) * 3")
    assert result["success"] is True
    assert result["result"] == 45


@pytest.mark.asyncio
async def test_calculation_agent_division() -> None:
    agent = CalculationAgent()
    result = await agent.calculate("10 / 3")
    assert result["success"] is True


@pytest.mark.asyncio
async def test_calculation_agent_error() -> None:
    agent = CalculationAgent()
    result = await agent.calculate("1/0")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_time_agent() -> None:
    agent = TimeAgent()
    result = await agent.get_current_time()
    assert "datetime" in result
    assert "date" in result
    assert "time" in result


@pytest.mark.asyncio
async def test_calendar_agent_no_auth() -> None:
    agent = CalendarAgent()
    result = await agent.get_events()
    assert "error" in result or "events" in result


@pytest.mark.asyncio
async def test_weather_agent_error() -> None:
    agent = WeatherAgent()
    result = await agent.get_weather("InvalidLocationXYZ123")
    assert "error" in result or "location" in result


@pytest.mark.asyncio
async def test_calendar_agent_get_events(mock_db) -> None:
    agent = CalendarAgent()
    result = await agent.get_events()
    assert isinstance(result, dict)


@pytest.mark.asyncio
async def test_system_monitor_agent_cpu() -> None:
    agent = SystemMonitorAgent()
    result = await agent.get_info("cpu")
    assert "cpu" in result


@pytest.mark.asyncio
async def test_system_monitor_agent_memory() -> None:
    agent = SystemMonitorAgent()
    result = await agent.get_info("memory")
    assert "memory" in result
