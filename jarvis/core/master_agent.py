from __future__ import annotations

import asyncio
import json
import logging
import re
from typing import Any, Optional

from openai import OpenAI

from jarvis.config import settings
from jarvis.config.constants import SYSTEM_PROMPT
from jarvis.memory.conversation import ConversationMemory
from jarvis.memory.short_term import ShortTermMemory
from jarvis.tools.function_tools import get_all_tool_definitions, register_all_tools
from jarvis.tools.tool_registry import ToolRegistry
from jarvis.ui.renderer import ResponseRenderer
from jarvis.utils.helpers import sanitize_input

logger = logging.getLogger("jarvis.core")

OLLAMA_TOOL_PROMPT = """You are JARVIS, an AI assistant for Arch Linux. You have access to tools.

When you need to use a tool, output a JSON block with exactly this format:
```tool
{{"name": "tool_name", "arguments": {{"arg1": "value1"}}}}
```

Available tools:
{tool_descriptions}

After calling a tool, you will receive the result. Use it to formulate your response.
If no tool is needed, respond conversationally.
"""


class MasterAgent:
    def __init__(
        self,
        conversation_memory: ConversationMemory,
        short_term_memory: ShortTermMemory,
        renderer: ResponseRenderer,
    ) -> None:
        self.conversation_memory = conversation_memory
        self.short_term_memory = short_term_memory
        self.renderer = renderer
        self.tool_registry = ToolRegistry()
        self.client: Optional[OpenAI] = None
        self._initialized = False

    async def initialize(self) -> None:
        if self._initialized:
            return
        try:
            self.client = OpenAI(
                api_key="ollama",
                base_url=f"{settings.ollama_host}/v1",
            )
            self.tool_registry = ToolRegistry()
            register_all_tools(self.tool_registry)
            self._initialized = True
            logger.info("MasterAgent initialized with Ollama (%s)", settings.ollama_model)
        except Exception as e:
            logger.error("Failed to initialize MasterAgent: %s", e)
            raise

    async def process_input(self, user_input: str) -> str:
        if not self._initialized:
            await self.initialize()

        user_input = sanitize_input(user_input)
        if not user_input:
            return "I didn't catch that. Could you repeat?"

        self.conversation_memory.add_message("user", user_input)
        self.short_term_memory.add({"role": "user", "content": user_input})

        history = self.conversation_memory.get_formatted_history(limit=20)
        response_text = await self._process_with_ollama(user_input, history)

        self.conversation_memory.add_message("assistant", response_text)
        self.short_term_memory.add({"role": "assistant", "content": response_text})

        return response_text

    async def _process_with_ollama(
        self, user_input: str, history: list[dict[str, Any]]
    ) -> str:
        if not self.client:
            return "Assistant not initialized. Check your Ollama connection."

        tools = get_all_tool_definitions()
        tool_descriptions = "\n".join(
            f"- {t['function']['name']}: {t['function']['description']}"
            for t in tools
        )

        system_content = OLLAMA_TOOL_PROMPT.format(tool_descriptions=tool_descriptions)

        messages = [{"role": "system", "content": system_content}]

        for msg in history:
            role = msg.get("role", "user")
            content = msg.get("parts", [{}])[0].get("text", "")
            if content:
                messages.append({"role": role, "content": content})

        messages.append({"role": "user", "content": user_input})

        max_turns = 10
        current_turn = 0

        while current_turn < max_turns:
            current_turn += 1
            try:
                response = await asyncio.to_thread(
                    self._sync_chat_completion,
                    messages,
                )

                content = response.choices[0].message.content or ""
                if not content:
                    return "I couldn't generate a response."

                tool_calls = self._parse_tool_calls(content)

                if not tool_calls:
                    clean_content = self._strip_tool_blocks(content)
                    return clean_content if clean_content else content

                for tool_call in tool_calls:
                    func_name = tool_call.get("name", "")
                    func_args = tool_call.get("arguments", {})

                    if self.tool_registry.requires_confirmation(func_name):
                        preview = self._format_preview(func_name, func_args)
                        confirmed = await self._request_confirmation(preview)
                        if not confirmed:
                            messages.append({
                                "role": "user",
                                "content": f"The user cancelled the action: {func_name}",
                            })
                            continue

                    result = await self.tool_registry.execute(func_name, **func_args)
                    result_str = json.dumps(result, default=str)[:4000]
                    messages.append({
                        "role": "user",
                        "content": f"Result of {func_name}: {result_str}\n\nGiven this result, respond to the user naturally.",
                    })

            except Exception as e:
                logger.exception("Ollama API call failed")
                return f"I encountered an error: {str(e)}"

        return "The conversation required too many steps. Please try a simpler request."

    def _parse_tool_calls(self, content: str) -> list[dict[str, Any]]:
        tool_calls = []

        pattern = r'```tool\s*\n?(.*?)```'
        matches = re.findall(pattern, content, re.DOTALL)
        for match in matches:
            try:
                parsed = json.loads(match.strip())
                if isinstance(parsed, dict) and "name" in parsed:
                    tool_calls.append(parsed)
            except json.JSONDecodeError:
                pass

        if not tool_calls:
            json_pattern = r'\{[^{}]*"name"[^{}]*"arguments"[^{}]*\}'
            matches = re.findall(json_pattern, content, re.DOTALL)
            for match in matches:
                try:
                    parsed = json.loads(match)
                    if isinstance(parsed, dict) and "name" in parsed:
                        tool_calls.append(parsed)
                except json.JSONDecodeError:
                    pass

        return tool_calls

    def _strip_tool_blocks(self, content: str) -> str:
        cleaned = re.sub(r'```tool\s*\n?.*?```', '', content, flags=re.DOTALL)
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned).strip()
        return cleaned

    def _sync_chat_completion(
        self,
        messages: list[dict[str, Any]],
    ) -> Any:
        assert self.client is not None
        return self.client.chat.completions.create(
            model=settings.ollama_model,
            messages=messages,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )

    def _format_preview(self, func_name: str, args: dict[str, Any]) -> str:
        previews = {
            "send_email": f"Send email to: {args.get('to', 'unknown')}\nSubject: {args.get('subject', 'N/A')}\nBody: {args.get('body', 'N/A')}",
            "create_calendar_event": f"Create event: {args.get('summary', 'Untitled')}\nDate: {args.get('date', 'N/A')}\nTime: {args.get('start_time', 'N/A')} - {args.get('end_time', 'N/A')}",
            "update_calendar_event": f"Update event ID: {args.get('event_id', 'N/A')}",
            "delete_calendar_event": f"Delete event ID: {args.get('event_id', 'N/A')}",
            "delete_reminder": f"Delete reminder ID: {args.get('reminder_id', 'N/A')}",
            "run_shell_command": f"Run command: {args.get('command', 'N/A')}",
        }
        return previews.get(func_name, f"Execute: {func_name} with {args}")

    async def _request_confirmation(self, preview: str) -> bool:
        self.renderer.display_confirmation(preview)
        try:
            import sys
            if sys.stdin.isatty():
                response = await asyncio.to_thread(input, "Approve? (y/N): ")
                return response.strip().lower() == "y"
            return False
        except Exception:
            return False

    async def process_voice_input(self, text: str) -> str:
        return await self.process_input(text)

    async def cleanup(self) -> None:
        logger.info("MasterAgent cleanup complete")
