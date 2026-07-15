from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional

from openai import OpenAI

from jarvis.agents.base import BaseAgent
from jarvis.config import settings

logger = logging.getLogger("jarvis.agents")


class ResearchAgent(BaseAgent):
    name = "research"
    description = "Performs deep research on topics using web search and AI analysis"

    def __init__(self) -> None:
        self.client: Optional[OpenAI] = None

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        topic = kwargs.get("topic", kwargs.get("input", ""))
        depth = kwargs.get("depth", "moderate")

        if not topic:
            return {"error": "No research topic provided"}

        search_results = await self._gather_information(topic)
        analysis = await self._analyze(topic, search_results, depth)

        return {
            "topic": topic,
            "analysis": analysis,
            "sources": search_results.get("results", []),
            "depth": depth,
        }

    async def _gather_information(self, topic: str) -> dict[str, Any]:
        from jarvis.agents.web_search import WebSearchAgent

        agent = WebSearchAgent()
        return await agent.search(topic, max_results=8)

    async def _analyze(
        self,
        topic: str,
        search_results: dict[str, Any],
        depth: str,
    ) -> str:
        if self.client is None:
            self.client = OpenAI(
                api_key=settings.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
            )

        results_text = str(search_results.get("results", []))

        prompt = f"""Research topic: {topic}

Search results:
{results_text}

Provide a well-structured analysis of this topic based on the search results.
Include key findings, different perspectives, and a summary.
Format using Markdown with sections."""

        try:
            response = await asyncio.to_thread(
                self._sync_analyze,
                prompt,
            )

            if response and response.choices:
                return response.choices[0].message.content or "Unable to generate analysis."

            return "Unable to generate analysis."
        except Exception as e:
            logger.error("Research analysis failed: %s", e)
            return f"Analysis unavailable due to: {str(e)}"

    def _sync_analyze(self, prompt: str) -> Any:
        assert self.client is not None
        return self.client.chat.completions.create(
            model=settings.groq_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=4096,
            temperature=0.3,
        )

    def get_capabilities(self) -> list[str]:
        return ["research", "analyze", "deep_dive"]
