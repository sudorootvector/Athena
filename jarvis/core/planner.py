from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Optional

from openai import OpenAI

from jarvis.config import settings

logger = logging.getLogger("jarvis.core")

PLANNER_PROMPT = """You are a task planner. Analyze the user's request and break it down into a sequence of tool calls needed to fulfill it.
Output ONLY a JSON array of steps. Each step has:
- "tool": the tool name to call
- "args": arguments for the tool
- "description": what this step does

If no tools are needed, output: [{"tool": "none", "args": {}, "description": "No tools needed"}]
"""


class Planner:
    def __init__(self) -> None:
        self.client: Optional[OpenAI] = None

    def initialize(self) -> None:
        if self.client is None:
            self.client = OpenAI(
                api_key=settings.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
            )

    async def plan(self, user_input: str, context: str = "") -> list[dict[str, Any]]:
        self.initialize()
        if not self.client:
            return self._fallback_plan(user_input)

        prompt = f"{PLANNER_PROMPT}\n\nContext: {context}\n\nUser request: {user_input}"

        try:
            response = await asyncio.to_thread(
                self._sync_plan,
                prompt,
            )

            if response and response.choices:
                text = response.choices[0].message.content or ""
                cleaned = text.strip().removeprefix("```json").removesuffix("```").strip()
                plan = json.loads(cleaned)
                if isinstance(plan, list):
                    logger.info("Planner generated %d steps", len(plan))
                    return plan

            return self._fallback_plan(user_input)

        except Exception as e:
            logger.warning("Planner failed, using fallback: %s", e)
            return self._fallback_plan(user_input)

    def _sync_plan(self, prompt: str) -> Any:
        assert self.client is not None
        return self.client.chat.completions.create(
            model=settings.groq_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=1024,
        )

    def _fallback_plan(self, user_input: str) -> list[dict[str, Any]]:
        return [{"tool": "conversation", "args": {"input": user_input}, "description": "Process user input"}]
