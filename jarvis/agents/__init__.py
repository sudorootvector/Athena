from jarvis.agents.base import BaseAgent
from jarvis.agents.conversation import ConversationAgent
from jarvis.agents.calendar import CalendarAgent
from jarvis.agents.email import EmailAgent
from jarvis.agents.browser import BrowserAgent
from jarvis.agents.web_search import WebSearchAgent
from jarvis.agents.research import ResearchAgent
from jarvis.agents.reminder import ReminderAgent
from jarvis.agents.file import FileAgent
from jarvis.agents.shell import ShellAgent
from jarvis.agents.weather import WeatherAgent
from jarvis.agents.news import NewsAgent
from jarvis.agents.calculation import CalculationAgent
from jarvis.agents.time_agent import TimeAgent
from jarvis.agents.system_monitor import SystemMonitorAgent

AGENT_REGISTRY = {
    "conversation": ConversationAgent,
    "calendar": CalendarAgent,
    "email": EmailAgent,
    "browser": BrowserAgent,
    "web_search": WebSearchAgent,
    "research": ResearchAgent,
    "reminder": ReminderAgent,
    "file": FileAgent,
    "shell": ShellAgent,
    "weather": WeatherAgent,
    "news": NewsAgent,
    "calculation": CalculationAgent,
    "time": TimeAgent,
    "system_monitor": SystemMonitorAgent,
}

__all__ = [
    "BaseAgent",
    "ConversationAgent",
    "CalendarAgent",
    "EmailAgent",
    "BrowserAgent",
    "WebSearchAgent",
    "ResearchAgent",
    "ReminderAgent",
    "FileAgent",
    "ShellAgent",
    "WeatherAgent",
    "NewsAgent",
    "CalculationAgent",
    "TimeAgent",
    "SystemMonitorAgent",
    "AGENT_REGISTRY",
]
