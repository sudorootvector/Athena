from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional

from openai import OpenAI

from jarvis.config import settings

logger = logging.getLogger("jarvis.core")


class ResponseGenerator:
    def __init__(self) -> None:
        self.client: Optional[OpenAI] = None

    def initialize(self) -> None:
        if self.client is None:
            self.client = OpenAI(
                api_key=settings.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
            )

    async def generate(
        self,
        user_input: str,
        agent_results: list[dict[str, Any]],
        conversation_history: list[dict[str, str]] | None = None,
    ) -> str:
        self.initialize()
        if not self.client:
            return self._fallback_response(agent_results)

        context_parts = []
        for result in agent_results:
            if result.get("success"):
                context_parts.append(f"Tool '{result.get('tool', 'unknown')}' returned: {result.get('result', {})}")
            else:
                context_parts.append(f"Tool '{result.get('tool', 'unknown')}' failed: {result.get('error', 'unknown error')}")

        context_str = "\n".join(context_parts)

        system_prompt = (
            "You are JARVIS, an AI assistant for Arch Linux. "
            "Generate a natural, conversational response based on the tool results. "
            "Be concise but informative. Format responses using Markdown when appropriate. "
            "If a tool returned an error, explain it helpfully."
        )

        prompt = f"""User request: {user_input}

Tool results:
{context_str}

Generate a natural response based on the above information.
"""

        try:
            response = await asyncio.to_thread(
                self._sync_generate,
                prompt,
                system_prompt,
            )

            if response and response.choices:
                return response.choices[0].message.content or self._fallback_response(agent_results)

            return self._fallback_response(agent_results)

        except Exception as e:
            logger.error("Response generation failed: %s", e)
            return self._fallback_response(agent_results)

    def _sync_generate(self, prompt: str, system: str) -> Any:
        assert self.client is not None
        return self.client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )

    def _fallback_response(self, results: list[dict[str, Any]]) -> str:
        parts = []
        for r in results:
            if r.get("success"):
                result = r.get("result", {})
                parts.append(str(result) if not isinstance(result, str) else result)
            else:
                parts.append(f"Error: {r.get('error', 'unknown')}")
        return "\n".join(parts) if parts else "No results available."
