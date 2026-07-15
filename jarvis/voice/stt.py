from __future__ import annotations

import logging
import tempfile
from pathlib import Path
from typing import Optional

from jarvis.config import settings

logger = logging.getLogger("jarvis.voice")


class SpeechToText:
    def __init__(self) -> None:
        self._provider = settings.stt_provider or "whisper"

    async def transcribe(self, audio_data: bytes) -> str:
        if self._provider == "whisper":
            return await self._transcribe_whisper(audio_data)
        logger.warning("No valid STT provider configured, falling back to whisper")
        return await self._transcribe_whisper(audio_data)

    async def _transcribe_whisper(self, audio_data: bytes) -> str:
        api_key = settings.openai_api_key or settings.groq_api_key
        base_url = "https://api.openai.com/v1"

        if not api_key:
            logger.error("No API key configured for Whisper STT")
            return ""

        if settings.stt_provider == "whisper" and not settings.openai_api_key:
            if settings.groq_api_key:
                api_key = settings.groq_api_key
                base_url = "https://api.groq.com/openai/v1"

        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key, base_url=base_url)

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp.write(audio_data)
                tmp_path = tmp.name

            try:
                import asyncio

                response = await asyncio.to_thread(
                    client.audio.transcriptions.create,
                    model=settings.whisper_model or "whisper-1",
                    file=open(tmp_path, "rb"),
                )
                return response.text or ""
            finally:
                Path(tmp_path).unlink(missing_ok=True)

        except ImportError:
            logger.error("OpenAI package not installed for Whisper STT")
            return ""
        except Exception as e:
            logger.error("Whisper STT failed: %s", e)
            return ""

    def _transcribe_fallback(self, audio_data: bytes) -> str:
        logger.info("No STT provider available, returning empty transcription")
        return ""
