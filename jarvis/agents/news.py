from __future__ import annotations

import logging
from typing import Any

from jarvis.agents.base import BaseAgent
from jarvis.agents.web_search import WebSearchAgent

logger = logging.getLogger("jarvis.agents")


class NewsAgent(BaseAgent):
    name = "news"
    description = "Fetches latest news on topics"

    async def get_news(self, topic: str = "latest", max_results: int = 5) -> dict[str, Any]:
        search_agent = WebSearchAgent()
        results = await search_agent.search(f"latest {topic} news 2026", max_results)
        return results

    async def get_headlines(self, max_results: int = 10) -> dict[str, Any]:
        return await self.get_news("top headlines", max_results)

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        topic = kwargs.get("topic", kwargs.get("input", "latest"))
        max_results = kwargs.get("max_results", 5)
        return await self.get_news(topic, max_results)

    def get_capabilities(self) -> list[str]:
        return ["news", "headlines", "current_events"]
