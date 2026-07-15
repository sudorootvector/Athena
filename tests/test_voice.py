from __future__ import annotations

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from jarvis.voice.vad import VoiceActivityDetector


class TestVAD:
    def test_energy_vad_speech(self) -> None:
        vad = VoiceActivityDetector(threshold=0.1)
        audio = (np.random.randn(480) * 10000).astype(np.int16).tobytes()
        assert vad.is_speech(audio) == True

    def test_energy_vad_silence(self) -> None:
        vad = VoiceActivityDetector(threshold=0.9)
        audio = (np.zeros(480, dtype=np.int16)).tobytes()
        assert vad.is_speech(audio) == False

    def test_process_frame_speech(self) -> None:
        vad = VoiceActivityDetector(min_speech_frames=1, threshold=0.01)
        vad._webrtc_vad = None
        audio = (np.random.randn(480) * 10000).astype(np.int16).tobytes()
        assert vad.process_frame(audio) is True

    def test_reset(self) -> None:
        vad = VoiceActivityDetector()
        vad._is_speaking = True
        vad.reset()
        assert vad.is_speaking() is False
