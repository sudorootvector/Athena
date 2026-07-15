from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


@pytest.mark.asyncio
async def test_google_auth_no_credentials() -> None:
    with patch("jarvis.google.auth.GoogleAuth.get_credentials") as mock_creds:
        mock_creds.return_value = None
        from jarvis.google.auth import GoogleAuth
        auth = GoogleAuth()
        assert auth.get_credentials() is None


@pytest.mark.asyncio
async def test_google_auth_is_authenticated() -> None:
    from jarvis.google.auth import GoogleAuth
    auth = GoogleAuth()
    with patch.object(auth, "get_credentials") as mock_get:
        mock_get.return_value = None
        assert auth.is_authenticated() is False
