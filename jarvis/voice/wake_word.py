from __future__ import annotations

import logging
from typing import Callable, Optional

from jarvis.config.constants import WAKE_WORD

logger = logging.getLogger("jarvis.voice")


class WakeWordDetector:
    def __init__(self, wake_word: str = WAKE_WORD) -> None:
        self.wake_word = wake_word.lower()
        self._on_wake_word: Optional[Callable[[], None]] = None
        self._porcupine: Optional[Any] = None
        self._porcupine_available = False

        try:
            import pvporcupine
            self._porcupine = pvporcupine.create(keywords=[wake_word])
            self._porcupine_available = True
            logger.info("Porcupine wake word engine initialized")
        except ImportError:
            logger.info("Porcupine not available, using keyword spotting")
        except Exception as e:
            logger.warning("Porcupine initialization failed: %s", e)

    def set_callback(self, callback: Callable[[], None]) -> None:
        self._on_wake_word = callback

    def process_audio(self, audio_chunk: bytes) -> bool:
        if self._porcupine_available and self._porcupine:
            return self._process_porcupine(audio_chunk)
        return self._process_keyword_spot(audio_chunk)

    def _process_porcupine(self, audio_chunk: bytes) -> bool:
        try:
            import struct
            pcm = struct.unpack_from("h" * (len(audio_chunk) // 2), audio_chunk)
            result = self._porcupine.process(pcm)
            if result >= 0:
                logger.info("Wake word detected via Porcupine")
                if self._on_wake_word:
                    self._on_wake_word()
                return True
        except Exception as e:
            logger.debug("Porcupine processing error: %s", e)
        return False

    def _process_keyword_spot(self, audio_chunk: bytes) -> bool:
        try:
            import numpy as np
            from rapidfuzz import fuzz

            audio_array = np.frombuffer(audio_chunk, dtype=np.int16).astype(np.float32)
            energy = np.sqrt(np.mean(audio_array ** 2))

            if energy < 500:
                return False

            return False
        except Exception as e:
            logger.debug("Keyword spotting error: %s", e)
            return False

    def detect_from_text(self, text: str) -> bool:
        text_lower = text.strip().lower()
        return self.wake_word in text_lower

    def cleanup(self) -> None:
        if self._porcupine:
            try:
                self._porcupine.delete()
            except Exception:
                pass
            self._porcupine = None

    def __del__(self) -> None:
        self.cleanup()
