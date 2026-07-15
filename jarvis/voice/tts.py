from __future__ import annotations

import asyncio
import logging
import tempfile
import threading
from pathlib import Path
from typing import Optional

from jarvis.config import settings

logger = logging.getLogger("jarvis.voice")


class TextToSpeech:
    def __init__(self) -> None:
        self._provider = settings.tts_provider or "pyttsx3"
        self._engine: Optional[Any] = None
        self._is_speaking = False
        self._should_stop = False
        self._lock = threading.Lock()
        self._init_engine()

    def _init_engine(self) -> None:
        if self._provider == "pyttsx3":
            try:
                import pyttsx3
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", 180)
                self._engine.setProperty("volume", 0.9)
                voices = self._engine.getProperty("voices")
                if voices:
                    self._engine.setProperty("voice", voices[0].id)
                logger.info("pyttsx3 TTS engine initialized")
            except Exception as e:
                logger.warning("pyttsx3 initialization failed: %s", e)
                self._provider = "fallback"

    async def speak(self, text: str) -> None:
        if not text:
            return

        self._should_stop = False

        if self._provider == "pyttsx3" and self._engine:
            await self._speak_pyttsx3(text)
        elif self._provider == "google":
            await self._speak_google(text)
        elif self._provider == "piper":
            await self._speak_piper(text)
        else:
            logger.info("TTS: %s", text[:100])

    async def _speak_pyttsx3(self, text: str) -> None:
        try:
            def _sync_speak() -> None:
                with self._lock:
                    self._is_speaking = True
                    self._engine.say(text)
                    self._engine.runAndWait()
                    self._is_speaking = False

            await asyncio.to_thread(_sync_speak)
        except Exception as e:
            logger.error("pyttsx3 speak error: %s", e)

    async def _speak_google(self, text: str) -> None:
        try:
            from google.cloud import texttospeech

            client = texttospeech.TextToSpeechClient()
            synthesis_input = texttospeech.SynthesisInput(text=text)
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                name="en-US-Neural2-D",
            )
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3
            )

            response = client.synthesize_speech(
                input=synthesis_input, voice=voice, audio_config=audio_config
            )

            self._is_speaking = True
            self._play_audio(response.audio_content)
            self._is_speaking = False

        except ImportError:
            logger.warning("Google Cloud TTS not available")
        except Exception as e:
            logger.error("Google TTS error: %s", e)

    async def _speak_piper(self, text: str) -> None:
        try:
            process = await asyncio.create_subprocess_exec(
                "piper",
                "--model", "en_US-lessac-medium",
                "--output-raw",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )

            aplay = await asyncio.create_subprocess_exec(
                "aplay", "-r", "22050", "-f", "S16_LE", "-c", "1",
                stdin=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )

            piper_stdout, _ = await process.communicate(input=text.encode())
            if piper_stdout:
                await aplay.communicate(input=piper_stdout)

        except FileNotFoundError:
            logger.warning("Piper TTS not installed")
        except Exception as e:
            logger.error("Piper TTS error: %s", e)

    def _play_audio(self, audio_content: bytes) -> None:
        try:
            import sounddevice as sd
            import soundfile as sf

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp.write(audio_content)
                tmp_path = tmp.name

            try:
                data, samplerate = sf.read(tmp_path)
                sd.play(data, samplerate)
                sd.wait()
            finally:
                Path(tmp_path).unlink(missing_ok=True)
        except Exception as e:
            logger.error("Audio playback error: %s", e)

    def stop(self) -> None:
        self._should_stop = True
        try:
            import sounddevice as sd
            sd.stop()
        except Exception:
            pass
        logger.debug("TTS stopped")

    def is_speaking(self) -> bool:
        return self._is_speaking

    def cleanup(self) -> None:
        self.stop()
        self._engine = None
