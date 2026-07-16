from __future__ import annotations

import asyncio
import logging
import signal
import sys
from typing import Any, Optional

from rich.console import Console
from rich.prompt import Prompt
from rich.text import Text

from jarvis.config import settings
from jarvis.core.master_agent import MasterAgent
from jarvis.database.connection import DatabaseConnection
from jarvis.database.migrations import run_migrations
from jarvis.memory.conversation import ConversationMemory
from jarvis.memory.short_term import ShortTermMemory
from jarvis.ui.renderer import ResponseRenderer
from jarvis.ui.styles import JARVIS_STYLES
from jarvis.utils.logger import get_logger

logger = get_logger("jarvis.ui")


class TerminalUI:
    def __init__(self) -> None:
        self.console = Console()
        self.renderer = ResponseRenderer(self.console)
        self.db: Optional[DatabaseConnection] = None
        self.master_agent: Optional[MasterAgent] = None
        self.conversation_memory: Optional[ConversationMemory] = None
        self.short_term_memory: Optional[ShortTermMemory] = None
        self._running = False
        self._voice_mode = settings.voice_mode or "text"
        self._voice_listener: Optional[Any] = None
        self._stt: Optional[Any] = None
        self._tts: Optional[Any] = None

    async def initialize(self) -> None:
        try:
            self.db = DatabaseConnection.get_instance()
            run_migrations(self.db)

            self.conversation_memory = ConversationMemory(self.db)
            self.short_term_memory = ShortTermMemory()

            self.renderer.display_info("Initializing JARVIS...")
            self.renderer.display_spinner("Loading core agents")

            self.master_agent = MasterAgent(
                conversation_memory=self.conversation_memory,
                short_term_memory=self.short_term_memory,
                renderer=self.renderer,
            )
            await self.master_agent.initialize()

            self.renderer.display_success("JARVIS initialized successfully")

            try:
                import httpx
                r = httpx.get(f"{settings.ollama_host}/api/tags", timeout=3)
                if r.status_code == 200:
                    self.renderer.display_info(f"Ollama ({settings.ollama_model}): Connected")
                else:
                    self.renderer.display_warning("Ollama: Not responding")
            except Exception:
                self.renderer.display_warning("Ollama: Not running (start with 'ollama serve')")

            self._init_voice_if_needed()

        except Exception as e:
            logger.exception("Initialization failed")
            self.renderer.display_error(f"Initialization failed: {e}")
            sys.exit(1)

    def _init_voice_if_needed(self) -> None:
        if self._voice_mode == "voice" or self._voice_mode == "wake":
            try:
                from jarvis.voice.listener import VoiceListener
                from jarvis.voice.stt import SpeechToText
                from jarvis.voice.tts import TextToSpeech

                self._voice_listener = VoiceListener()
                self._stt = SpeechToText()
                self._tts = TextToSpeech()
                logger.info("Voice system initialized")
            except Exception as e:
                logger.warning("Voice initialization failed: %s", e)
                self._voice_mode = "text"

    async def run(self) -> None:
        self._running = True
        self.renderer.clear()
        self.renderer.display_welcome()

        if self._voice_mode == "voice":
            self._start_voice_listener()

        while self._running:
            try:
                user_input = await self._get_input()

                if not user_input:
                    continue

                if user_input.startswith("/"):
                    await self._handle_command(user_input)
                    continue

                self.renderer.display_divider()
                self.renderer.display_user_input(user_input)

                response = await self.master_agent.process_input(user_input)

                if response:
                    self.renderer.display_response(response)
                    if self._tts and self._voice_mode == "voice":
                        await self._tts.speak(response)

                self.renderer.display_divider()

            except KeyboardInterrupt:
                self._handle_exit()
                break
            except EOFError:
                self._handle_exit()
                break
            except Exception as e:
                logger.exception("Error in main loop")
                self.renderer.display_error(str(e))

    async def _get_input(self) -> Optional[str]:
        if self._voice_mode == "text":
            try:
                return await asyncio.to_thread(
                    Prompt.ask,
                    "\n[bold cyan]You[/bold cyan]",
                    console=self.console,
                )
            except (KeyboardInterrupt, EOFError):
                return None
        return await self._get_voice_input()

    async def _get_voice_input(self) -> Optional[str]:
        if not self._voice_listener or not self._stt:
            self._voice_mode = "text"
            return await self._get_input()

        self.renderer.print(
            Text("Listening... (press Enter for push-to-talk)", style="dim")
        )

        try:
            audio_data = await asyncio.to_thread(self._voice_listener.record_audio)
            if audio_data:
                self.renderer.display_spinner("Transcribing...")
                text = await self._stt.transcribe(audio_data)
                if text:
                    return text
                return None
        except Exception as e:
            logger.error("Voice input error: %s", e)
        return None

    def _start_voice_listener(self) -> None:
        if not self._voice_listener:
            return

        def on_speech(audio_data: bytes) -> None:
            logger.debug("Speech detected: %d bytes", len(audio_data))

        self._voice_listener.set_callbacks(on_speech_end=on_speech)

    async def _handle_command(self, command: str) -> None:
        cmd = command[1:].strip().lower()

        if cmd == "exit" or cmd == "quit":
            self._handle_exit()
        elif cmd == "help":
            self.renderer.display_welcome()
        elif cmd == "clear":
            self.renderer.clear()
        elif cmd == "voice":
            self._voice_mode = "voice"
            self._init_voice_if_needed()
            self.renderer.display_success("Voice mode activated")
        elif cmd == "text":
            self._voice_mode = "text"
            self.renderer.display_success("Text mode activated")
        elif cmd == "mode wake":
            self._voice_mode = "wake"
            self._init_voice_if_needed()
            self.renderer.display_success("Wake word mode activated")
        elif cmd == "session new":
            if self.conversation_memory:
                session_id = self.conversation_memory.new_session()
                self.renderer.display_success(f"New session: {session_id[:8]}...")
        elif cmd == "session list":
            if self.conversation_memory:
                sessions = self.conversation_memory.get_all_sessions()
                for s in sessions[:10]:
                    self.renderer.print(f"  {s[:8]}...")
        elif cmd == "auth google":
            from jarvis.google.auth import GoogleAuth
            auth = GoogleAuth()
            if auth.authenticate():
                self.renderer.display_success("Google authentication successful")
                self.renderer.display_info("Gmail and Calendar integration now available")
            else:
                self.renderer.display_error("Google authentication failed")
        elif cmd.startswith("model "):
            model = cmd[6:].strip()
            if model:
                import os
                os.environ["OLLAMA_MODEL"] = model
                settings.ollama_model = model
                self.renderer.display_success(f"Model set to: {model}")
            else:
                self.renderer.display_info(f"Current model: {settings.ollama_model}")
        elif cmd.startswith("mode "):
            mode = cmd[5:].strip()
            if mode in ("text", "voice", "wake"):
                self._voice_mode = mode
                self.renderer.display_success(f"Mode set to: {mode}")
            else:
                self.renderer.display_error(f"Unknown mode: {mode}")
        else:
            self.renderer.display_error(f"Unknown command: {cmd}")

    def _handle_exit(self) -> None:
        self._running = False
        self.renderer.print()
        self.renderer.display_info("Shutting down JARVIS...")
        if self._voice_listener:
            self._voice_listener.cleanup()
        if self._tts:
            self._tts.cleanup()
        self.renderer.print(
            Text("\nGoodbye!", style=JARVIS_STYLES["jarvis_name"])
        )

    async def cleanup(self) -> None:
        self._running = False
        if self.master_agent:
            await self.master_agent.cleanup()
        if self._voice_listener:
            self._voice_listener.cleanup()
        if self._tts:
            self._tts.cleanup()
        if self.db:
            self.db.close()
