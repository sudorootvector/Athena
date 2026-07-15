from __future__ import annotations

import logging
from typing import Optional

import numpy as np

logger = logging.getLogger("jarvis.voice")


class VoiceActivityDetector:
    def __init__(
        self,
        sample_rate: int = 16000,
        frame_ms: int = 30,
        threshold: float = 0.3,
        min_speech_frames: int = 3,
        min_silence_frames: int = 10,
    ) -> None:
        self.sample_rate = sample_rate
        self.frame_size = int(sample_rate * frame_ms / 1000)
        self.threshold = threshold
        self.min_speech_frames = min_speech_frames
        self.min_silence_frames = min_silence_frames
        self._silence_count = 0
        self._speech_count = 0
        self._is_speaking = False
        self._webrtc_vad: Optional[Any] = None
        self._init_webrtc()

    def _init_webrtc(self) -> None:
        try:
            import webrtcvad
            self._webrtc_vad = webrtcvad.Vad(2)
            logger.debug("WebRTC VAD initialized")
        except ImportError:
            logger.debug("WebRTC VAD not available, using energy-based VAD")

    def is_speech(self, audio_chunk: bytes) -> bool:
        if self._webrtc_vad is not None:
            try:
                return self._webrtc_vad.is_speech(audio_chunk, self.sample_rate)
            except Exception:
                pass

        return self._energy_vad(audio_chunk)

    def _energy_vad(self, audio_chunk: bytes) -> bool:
        audio_array = np.frombuffer(audio_chunk, dtype=np.int16).astype(np.float32)
        energy = np.sqrt(np.mean(audio_array ** 2))
        return energy > self.threshold * 32768

    def process_frame(self, audio_chunk: bytes) -> bool:
        speech = self.is_speech(audio_chunk)

        if speech:
            self._speech_count += 1
            self._silence_count = 0
            if self._speech_count >= self.min_speech_frames:
                self._is_speaking = True
        else:
            self._silence_count += 1
            if self._is_speaking and self._silence_count >= self.min_silence_frames:
                self._is_speaking = False
                return False

        return self._is_speaking

    def is_speaking(self) -> bool:
        return self._is_speaking

    def reset(self) -> None:
        self._silence_count = 0
        self._speech_count = 0
        self._is_speaking = False
