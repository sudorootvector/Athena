from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings

from jarvis.config.constants import DEFAULT_DATABASE_PATH, DEFAULT_LOG_PATH


class Settings(BaseSettings):
    ollama_host: str = Field("http://localhost:11434", validation_alias="OLLAMA_HOST")
    ollama_model: str = Field("qwen2.5-coder:7b", validation_alias="OLLAMA_MODEL")

    google_client_id: str = Field("", validation_alias="GOOGLE_CLIENT_ID")
    google_client_secret: str = Field("", validation_alias="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = Field(
        "http://localhost:8080", validation_alias="GOOGLE_REDIRECT_URI"
    )

    database_path: str = Field(
        str(DEFAULT_DATABASE_PATH), validation_alias="DATABASE_PATH"
    )
    log_path: str = Field(str(DEFAULT_LOG_PATH), validation_alias="LOG_PATH")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")

    voice_mode: str = Field("text", validation_alias="VOICE_MODE")
    stt_provider: str = Field("whisper", validation_alias="STT_PROVIDER")
    tts_provider: str = Field("pyttsx3", validation_alias="TTS_PROVIDER")
    search_provider: str = Field("duckduckgo", validation_alias="SEARCH_PROVIDER")
    wake_word_enabled: bool = Field(False, validation_alias="WAKE_WORD_ENABLED")

    openai_api_key: str = Field("", validation_alias="OPENAI_API_KEY")
    whisper_model: str = Field("whisper-1", validation_alias="WHISPER_MODEL")

    max_tokens: int = Field(1024, validation_alias="MAX_TOKENS")
    temperature: float = Field(0.7, validation_alias="TEMPERATURE")

    debug: bool = Field(False, validation_alias="DEBUG")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    @property
    def database_dir(self) -> Path:
        return Path(self.database_path).parent

    @property
    def log_dir(self) -> Path:
        return Path(self.log_path).parent

    def ensure_dirs(self) -> None:
        self.database_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)


