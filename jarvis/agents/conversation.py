from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional

from openai import OpenAI

from jarvis.agents.base import BaseAgent
from jarvis.config import settings

logger = logging.getLogger("jarvis.agents")


class ConversationAgent(BaseAgent):
    name = "conversation"
    description = "Handles general conversation and chat"

    def __init__(self) -> None:
        self.client: Optional[OpenAI] = None

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        user_input = kwargs.get("input", "")
        history = kwargs.get("history", [])

        if not user_input:
            return {"response": "No input provided"}

        if self.client is None:
            self.client = OpenAI(
                api_key=settings.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
            )

        try:
            messages = [{"role": "system", "content": "You are JARVIS, a helpful AI assistant for Arch Linux."}]
            for msg in history:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if content:
                    messages.append({"role": role, "content": content})
            messages.append({"role": "user", "content": user_input})

            response = await asyncio.to_thread(
                self._sync_chat,
                messages,
            )

            if response and response.choices:
                text = response.choices[0].message.content or ""
                return {"response": text}

            return {"response": "I'm not sure how to respond to that."}

        except Exception as e:
            logger.error("Conversation agent error: %s", e)
            return {"response": f"I encountered an error: {str(e)}"}

    def _sync_chat(self, messages: list[dict[str, str]]) -> Any:
        assert self.client is not None
        return self.client.chat.completions.create(
            model=settings.groq_model,
            messages=messages,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )

    def get_capabilities(self) -> list[str]:
        return ["chat", "conversation", "general_qa"]
