from __future__ import annotations

import asyncio
import logging
import queue
import threading
from typing import Callable, Optional

import numpy as np

from jarvis.config import settings
from jarvis.config.constants import AUDIO_SAMPLE_RATE, RECORD_TIMEOUT, SILENCE_DURATION
from jarvis.voice.vad import VoiceActivityDetector

logger = logging.getLogger("jarvis.voice")


class VoiceListener:
    def __init__(self) -> None:
        self._audio_queue: queue.Queue[bytes] = queue.Queue()
        self._stream: Optional[Any] = None
        self._is_listening = False
        self._is_recording = False
        self._recorded_frames: list[bytes] = []
        self._on_speech_detected: Optional[Callable[[], None]] = None
        self._on_speech_end: Optional[Callable[[bytes], None]] = None
        self._vad = VoiceActivityDetector()
        self._thread: Optional[threading.Thread] = None

    def set_callbacks(
        self,
        on_speech_detected: Optional[Callable[[], None]] = None,
        on_speech_end: Optional[Callable[[bytes], None]] = None,
    ) -> None:
        self._on_speech_detected = on_speech_detected
        self._on_speech_end = on_speech_end

    def start_listening(self) -> None:
        if self._is_listening:
            return
        self._is_listening = True

        try:
            import sounddevice as sd
            self._stream = sd.InputStream(
                samplerate=AUDIO_SAMPLE_RATE,
                channels=1,
                dtype="int16",
                callback=self._audio_callback,
                blocksize=int(AUDIO_SAMPLE_RATE * 0.03),
            )
            self._stream.start()
            self._thread = threading.Thread(target=self._process_audio, daemon=True)
            self._thread.start()
            logger.info("Voice listener started")
        except Exception as e:
            logger.error("Failed to start voice listener: %s", e)
            self._is_listening = False

    def _audio_callback(
        self, indata: np.ndarray, frames: int, time_info: Any, status: Any
    ) -> None:
        if status:
            logger.warning("Audio callback status: %s", status)
        self._audio_queue.put(indata.tobytes())

    def _process_audio(self) -> None:
        silence_frames = 0
        speech_frames = 0
        required_silence = int(SILENCE_DURATION / 0.03)

        while self._is_listening:
            try:
                audio_chunk = self._audio_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            is_speech = self._vad.process_frame(audio_chunk)

            if is_speech:
                if not self._is_recording:
                    self._is_recording = True
                    self._recorded_frames = []
                    logger.debug("Speech started")
                    if self._on_speech_detected:
                        self._on_speech_detected()

                self._recorded_frames.append(audio_chunk)
                speech_frames += 1
                silence_frames = 0
            elif self._is_recording:
                self._recorded_frames.append(audio_chunk)
                silence_frames += 1

                if silence_frames >= required_silence:
                    self._finalize_recording()
                    self._is_recording = False
                    silence_frames = 0
                    speech_frames = 0

    def _finalize_recording(self) -> None:
        if not self._recorded_frames:
            return

        audio_data = b"".join(self._recorded_frames)
        logger.debug("Speech ended, captured %d bytes", len(audio_data))

        if self._on_speech_end:
            self._on_speech_end(audio_data)

        self._recorded_frames = []

    def stop_listening(self) -> None:
        self._is_listening = False
        if self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception as e:
                logger.error("Error stopping stream: %s", e)
            self._stream = None
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2)
        logger.info("Voice listener stopped")

    def record_audio(self, timeout: float = RECORD_TIMEOUT) -> Optional[bytes]:
        try:
            import sounddevice as sd
            frames = int(AUDIO_SAMPLE_RATE * timeout)
            recording = sd.rec(
                frames,
                samplerate=AUDIO_SAMPLE_RATE,
                channels=1,
                dtype="int16",
            )
            sd.wait()
            return recording.tobytes()
        except Exception as e:
            logger.error("Failed to record audio: %s", e)
            return None

    def is_listening(self) -> bool:
        return self._is_listening

    def cleanup(self) -> None:
        self.stop_listening()
