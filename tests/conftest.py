from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def mock_settings() -> None:
    with patch("jarvis.config.settings") as mock:
        mock.groq_api_key = "gsk_test-key"
        mock.groq_model = "llama-3.1-8b-instant"
        mock.google_client_id = "test-client-id"
        mock.google_client_secret = "test-client-secret"
        mock.google_redirect_uri = "http://localhost:8080"
        mock.database_path = ":memory:"
        mock.log_path = "/tmp/jarvis_test.log"
        mock.log_level = "DEBUG"
        mock.voice_mode = "text"
        mock.stt_provider = "whisper"
        mock.tts_provider = "pyttsx3"
        mock.search_provider = "duckduckgo"
        mock.wake_word_enabled = False
        mock.max_tokens = 4096
        mock.temperature = 0.7
        mock.debug = True
        yield


@pytest.fixture
def mock_db() -> MagicMock:
    db = MagicMock()
    db.execute.return_value = MagicMock()
    db.fetchone.return_value = None
    db.fetchall.return_value = []
    db.commit.return_value = None
    return db


@pytest.fixture
def mock_openai_client() -> MagicMock:
    client = MagicMock()
    mock_choice = MagicMock()
    mock_message = MagicMock()
    mock_message.content = "Test response"
    mock_message.tool_calls = None
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    client.chat.completions.create.return_value = mock_response
    return client
