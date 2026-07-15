from __future__ import annotations

from typing import Any

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_calendar_events",
            "description": "Get calendar events for a date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "YYYY-MM-DD (default today)"},
                    "max_results": {"type": "integer", "description": "Max events"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_calendar_event",
            "description": "Create calendar event. Requires confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "summary": {"type": "string", "description": "Event title"},
                    "date": {"type": "string", "description": "YYYY-MM-DD"},
                    "start_time": {"type": "string", "description": "HH:MM"},
                    "end_time": {"type": "string", "description": "HH:MM"},
                },
                "required": ["summary", "date", "start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_calendar_event",
            "description": "Update calendar event. Requires confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {"type": "string", "description": "Event ID"},
                    "summary": {"type": "string", "description": "New title"},
                    "date": {"type": "string", "description": "YYYY-MM-DD"},
                    "start_time": {"type": "string", "description": "HH:MM"},
                    "end_time": {"type": "string", "description": "HH:MM"},
                },
                "required": ["event_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_calendar_event",
            "description": "Delete calendar event. Requires confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {"type": "string", "description": "Event ID"},
                },
                "required": ["event_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_emails",
            "description": "Get Gmail inbox emails.",
            "parameters": {
                "type": "object",
                "properties": {
                    "max_results": {"type": "integer", "description": "Max emails"},
                    "query": {"type": "string", "description": "Search filter"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Send email. Requires confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string", "description": "Recipient"},
                    "subject": {"type": "string", "description": "Subject"},
                    "body": {"type": "string", "description": "Body"},
                },
                "required": ["to", "subject", "body"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "draft_email",
            "description": "Draft email in Gmail.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string", "description": "Recipient"},
                    "subject": {"type": "string", "description": "Subject"},
                    "body": {"type": "string", "description": "Body"},
                },
                "required": ["to", "subject", "body"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "reply_to_email",
            "description": "Reply to email. Requires confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "message_id": {"type": "string", "description": "Message ID"},
                    "body": {"type": "string", "description": "Reply body"},
                },
                "required": ["message_id", "body"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search web for current info (news, weather, events).",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "max_results": {"type": "integer", "description": "Max results"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather for a location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "City name"},
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_news",
            "description": "Get latest news on a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "News topic"},
                    "max_results": {"type": "integer", "description": "Max articles"},
                },
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "set_reminder",
            "description": "Set a reminder.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Reminder text"},
                    "remind_at": {"type": "string", "description": "YYYY-MM-DD HH:MM"},
                },
                "required": ["text", "remind_at"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_reminders",
            "description": "Get all pending reminders.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_reminder",
            "description": "Delete a reminder.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reminder_id": {"type": "integer", "description": "Reminder ID"},
                },
                "required": ["reminder_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Open an app (firefox, code, terminal, etc).",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "App name"},
                },
                "required": ["app_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory path"},
                    "pattern": {"type": "string", "description": "Glob filter"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search files by name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term"},
                    "path": {"type": "string", "description": "Search directory"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file's contents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"},
                    "max_lines": {"type": "integer", "description": "Max lines"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_shell_command",
            "description": "Execute a shell command.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Command"},
                    "timeout": {"type": "integer", "description": "Timeout seconds"},
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Calculate a math expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Expression"},
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_info",
            "description": "Get CPU/memory/disk/GPU/process/package/network info.",
            "parameters": {
                "type": "object",
                "properties": {
                    "info_type": {
                        "type": "string",
                        "enum": ["cpu", "memory", "disk", "gpu", "processes", "packages", "network", "all"],
                        "description": "Info type",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get current date/time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {"type": "string", "description": "Timezone"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "remember_fact",
            "description": "Remember a fact about the user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "Fact key"},
                    "value": {"type": "string", "description": "Fact value"},
                },
                "required": ["key", "value"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "forget_fact",
            "description": "Forget a remembered fact.",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "Fact key"},
                },
                "required": ["key"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_memory",
            "description": "Search stored memories and facts.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Get current stock price for a ticker symbol.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "e.g. AAPL, GOOGL"},
                },
                "required": ["ticker"],
            },
        },
    },
]


def get_all_tool_definitions() -> list[dict[str, Any]]:
    return TOOL_DEFINITIONS


def register_all_tools(registry: Any) -> None:
    from jarvis.agents.calendar import CalendarAgent
    from jarvis.agents.email import EmailAgent
    from jarvis.agents.web_search import WebSearchAgent
    from jarvis.agents.reminder import ReminderAgent
    from jarvis.agents.browser import BrowserAgent
    from jarvis.agents.file import FileAgent
    from jarvis.agents.shell import ShellAgent
    from jarvis.agents.calculation import CalculationAgent
    from jarvis.agents.system_monitor import SystemMonitorAgent
    from jarvis.agents.time_agent import TimeAgent
    from jarvis.memory.long_term import LongTermMemory
    from jarvis.database.connection import DatabaseConnection

    db = DatabaseConnection.get_instance()

    calendar_agent = CalendarAgent()
    email_agent = EmailAgent()
    search_agent = WebSearchAgent()
    reminder_agent = ReminderAgent(db)
    browser_agent = BrowserAgent()
    file_agent = FileAgent()
    shell_agent = ShellAgent()
    calc_agent = CalculationAgent()
    monitor_agent = SystemMonitorAgent()
    time_agent = TimeAgent()
    long_term_memory = LongTermMemory(db)

    registry.register("get_calendar_events", "Get calendar events", calendar_agent.get_events, {"type": "object", "properties": {"date": {"type": "string"}, "max_results": {"type": "integer"}}})
    registry.register("create_calendar_event", "Create calendar event", calendar_agent.create_event, {"type": "object", "properties": {"summary": {"type": "string"}, "description": {"type": "string"}, "date": {"type": "string"}, "start_time": {"type": "string"}, "end_time": {"type": "string"}, "timezone": {"type": "string"}}}, requires_confirmation=True)
    registry.register("update_calendar_event", "Update calendar event", calendar_agent.update_event, {"type": "object", "properties": {"event_id": {"type": "string"}, "summary": {"type": "string"}, "date": {"type": "string"}, "start_time": {"type": "string"}, "end_time": {"type": "string"}}}, requires_confirmation=True)
    registry.register("delete_calendar_event", "Delete calendar event", calendar_agent.delete_event, {"type": "object", "properties": {"event_id": {"type": "string"}}}, requires_confirmation=True)
    registry.register("get_emails", "Get Gmail emails", email_agent.get_emails, {"type": "object", "properties": {"max_results": {"type": "integer"}, "query": {"type": "string"}}})
    registry.register("send_email", "Send email", email_agent.send_email, {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}}}, requires_confirmation=True)
    registry.register("draft_email", "Draft email", email_agent.draft_email, {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}}})
    registry.register("reply_to_email", "Reply to email", email_agent.reply_to_email, {"type": "object", "properties": {"message_id": {"type": "string"}, "body": {"type": "string"}}}, requires_confirmation=True)
    registry.register("web_search", "Search web", search_agent.search, {"type": "object", "properties": {"query": {"type": "string"}, "max_results": {"type": "integer"}}})
    registry.register("get_weather", "Get weather", search_agent.get_weather, {"type": "object", "properties": {"location": {"type": "string"}}})
    registry.register("get_news", "Get news", search_agent.get_news, {"type": "object", "properties": {"topic": {"type": "string"}, "max_results": {"type": "integer"}}})
    registry.register("set_reminder", "Set reminder", reminder_agent.set_reminder, {"type": "object", "properties": {"text": {"type": "string"}, "remind_at": {"type": "string"}}})
    registry.register("get_reminders", "Get reminders", reminder_agent.get_reminders, {"type": "object", "properties": {}})
    registry.register("delete_reminder", "Delete reminder", reminder_agent.delete_reminder, {"type": "object", "properties": {"reminder_id": {"type": "integer"}}})
    registry.register("open_application", "Open app", browser_agent.open_application, {"type": "object", "properties": {"app_name": {"type": "string"}}})
    registry.register("list_files", "List files", file_agent.list_files, {"type": "object", "properties": {"path": {"type": "string"}, "pattern": {"type": "string"}}})
    registry.register("search_files", "Search files", file_agent.search_files, {"type": "object", "properties": {"query": {"type": "string"}, "path": {"type": "string"}}})
    registry.register("read_file", "Read file", file_agent.read_file, {"type": "object", "properties": {"path": {"type": "string"}, "max_lines": {"type": "integer"}}})
    registry.register("run_shell_command", "Run command", shell_agent.run_command, {"type": "object", "properties": {"command": {"type": "string"}, "timeout": {"type": "integer"}}})
    registry.register("calculate", "Calculate", calc_agent.calculate, {"type": "object", "properties": {"expression": {"type": "string"}}})
    registry.register("get_system_info", "Get system info", monitor_agent.get_info, {"type": "object", "properties": {"info_type": {"type": "string", "enum": ["cpu", "memory", "disk", "gpu", "processes", "packages", "network", "all"]}}})
    registry.register("get_current_time", "Get time", time_agent.get_current_time, {"type": "object", "properties": {"timezone": {"type": "string"}}})
    registry.register("remember_fact", "Remember fact", long_term_memory.remember, {"type": "object", "properties": {"key": {"type": "string"}, "value": {"type": "string"}}})
    registry.register("forget_fact", "Forget fact", long_term_memory.forget, {"type": "object", "properties": {"key": {"type": "string"}}})
    registry.register("search_memory", "Search memory", long_term_memory.search, {"type": "object", "properties": {"query": {"type": "string"}}})
