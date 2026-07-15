# Agents Reference

## Available Agents

| Agent | Module | Capabilities |
|-------|--------|--------------|
| Conversation | `agents/conversation.py` | Chat, general Q&A |
| Calendar | `agents/calendar.py` | Google Calendar events |
| Email | `agents/email.py` | Gmail read/send/draft |
| Browser | `agents/browser.py` | Open applications |
| WebSearch | `agents/web_search.py` | Web search, weather, news |
| Research | `agents/research.py` | Deep topic research |
| Reminder | `agents/reminder.py` | Set/list/delete reminders |
| File | `agents/file.py` | File operations |
| Shell | `agents/shell.py` | Command execution |
| Weather | `agents/weather.py` | Weather forecasts |
| News | `agents/news.py` | Latest headlines |
| Calculation | `agents/calculation.py` | Math, currency conversion |
| Time | `agents/time_agent.py` | Date/time, timezone |
| SystemMonitor | `agents/system_monitor.py` | CPU, memory, disk, GPU |

## Adding a New Agent

1. Create `agents/my_agent.py`:

```python
from jarvis.agents.base import BaseAgent

class MyAgent(BaseAgent):
    name = "my_agent"
    description = "What this agent does"

    async def run(self, **kwargs):
        # Your logic here
        return {"result": "success"}
```

2. Register in `agents/__init__.py`:

```python
from jarvis.agents.my_agent import MyAgent

AGENT_REGISTRY["my_agent"] = MyAgent
```

3. Add tool definition in `tools/function_tools.py`:

```python
TOOL_DEFINITIONS.append({
    "name": "my_tool",
    "description": "Tool description",
    "parameters": {...},
})
```

4. Register handler in `register_all_tools()`.

## Agent Design Principles

- **Stateless**: Agents should not maintain state between runs
- **Async**: All `run()` methods are async
- **Graceful errors**: Return error dicts, don't crash
- **Minimal dependencies**: Import heavy libraries lazily
- **Type hints**: Full type annotations required
