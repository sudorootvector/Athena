from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from jarvis.config import settings

logger = logging.getLogger("jarvis.google")

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

TOKEN_DIR = Path.home() / ".config" / "jarvis"
TOKEN_FILE = TOKEN_DIR / "google_token.json"
CREDENTIALS_FILE = TOKEN_DIR / "credentials.json"


class GoogleAuth:
    def __init__(self) -> None:
        self.creds: Optional[Credentials] = None
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        TOKEN_DIR.mkdir(parents=True, exist_ok=True)

    def get_credentials(self) -> Optional[Credentials]:
        if self.creds and self.creds.valid:
            return self.creds

        if TOKEN_FILE.exists():
            try:
                self.creds = Credentials.from_authorized_user_file(
                    str(TOKEN_FILE), SCOPES
                )
            except Exception as e:
                logger.error("Failed to load credentials: %s", e)

        if self.creds and self.creds.expired and self.creds.refresh_token:
            try:
                self.creds.refresh(Request())
                self._save_token()
                return self.creds
            except Exception as e:
                logger.error("Failed to refresh token: %s", e)

        if self.creds and self.creds.valid:
            return self.creds

        return None

    def authenticate(self) -> bool:
        creds = self.get_credentials()
        if creds and creds.valid:
            return True

        client_config = self._get_client_config()
        if not client_config:
            logger.error("No Google OAuth credentials configured")
            return False

        try:
            flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
            self.creds = flow.run_local_server(port=0)
            self._save_token()
            return True
        except Exception as e:
            logger.error("Authentication failed: %s", e)
            return False

    def _get_client_config(self) -> Optional[dict[str, Any]]:
        if CREDENTIALS_FILE.exists():
            try:
                with open(CREDENTIALS_FILE) as f:
                    return json.load(f)
            except Exception:
                pass

        client_id = settings.google_client_id
        client_secret = settings.google_client_secret
        redirect_uri = settings.google_redirect_uri

        if client_id and client_secret:
            return {
                "installed": {
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uris": [redirect_uri],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            }

        return None

    def _save_token(self) -> None:
        if self.creds:
            try:
                token_data = {
                    "token": self.creds.token,
                    "refresh_token": self.creds.refresh_token,
                    "token_uri": self.creds.token_uri,
                    "client_id": self.creds.client_id,
                    "client_secret": self.creds.client_secret,
                    "scopes": self.creds.scopes,
                }
                with open(TOKEN_FILE, "w") as f:
                    json.dump(token_data, f)
                logger.info("Token saved to %s", TOKEN_FILE)
            except Exception as e:
                logger.error("Failed to save token: %s", e)

    def is_authenticated(self) -> bool:
        return self.get_credentials() is not None

    def revoke(self) -> None:
        if TOKEN_FILE.exists():
            TOKEN_FILE.unlink()
        self.creds = None
        logger.info("Google authentication revoked")

    @staticmethod
    def get_service(service_name: str, version: str, credentials: Credentials) -> Any:
        from googleapiclient.discovery import build

        return build(service_name, version, credentials=credentials)
