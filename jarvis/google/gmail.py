from __future__ import annotations

import base64
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any, Optional

from jarvis.google.auth import GoogleAuth

logger = logging.getLogger("jarvis.google")


class GmailService:
    def __init__(self) -> None:
        self.auth = GoogleAuth()
        self.service: Optional[Any] = None

    def _ensure_service(self) -> Any:
        if self.service is not None:
            return self.service

        creds = self.auth.get_credentials()
        if not creds:
            if not self.auth.authenticate():
                raise RuntimeError("Gmail authentication failed")
            creds = self.auth.get_credentials()

        self.service = GoogleAuth.get_service("gmail", "v1", creds)
        return self.service

    async def list_messages(
        self,
        max_results: int = 10,
        query: Optional[str] = None,
        label_ids: Optional[list[str]] = None,
    ) -> list[dict[str, Any]]:
        import asyncio

        service = self._ensure_service()
        try:
            def _sync_list() -> Any:
                request = service.users().messages()
                params = {
                    "userId": "me",
                    "maxResults": min(max_results, 50),
                }
                if query:
                    params["q"] = query
                if label_ids:
                    params["labelIds"] = label_ids
                return request.list(**params).execute()

            result = await asyncio.to_thread(_sync_list)
            return result.get("messages", [])
        except Exception as e:
            logger.error("Failed to list messages: %s", e)
            raise

    async def get_message(self, message_id: str) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()
        try:
            def _sync_get() -> Any:
                return (
                    service.users()
                    .messages()
                    .get(userId="me", id=message_id, format="full")
                    .execute()
                )

            msg = await asyncio.to_thread(_sync_get)
            return self._parse_message(msg)
        except Exception as e:
            logger.error("Failed to get message %s: %s", message_id, e)
            raise

    def _parse_message(self, msg: dict[str, Any]) -> dict[str, Any]:
        headers = {}
        for header in msg.get("payload", {}).get("headers", []):
            headers[header.get("name", "").lower()] = header.get("value", "")

        body = ""
        if "parts" in msg.get("payload", {}):
            for part in msg["payload"]["parts"]:
                if part.get("mimeType") == "text/plain":
                    data = part.get("body", {}).get("data", "")
                    if data:
                        body = self._decode_base64(data)
                    break
        else:
            data = msg.get("payload", {}).get("body", {}).get("data", "")
            if data:
                body = self._decode_base64(data)

        return {
            "id": msg.get("id", ""),
            "thread_id": msg.get("threadId", ""),
            "subject": headers.get("subject", "No Subject"),
            "from": headers.get("from", "Unknown"),
            "to": headers.get("to", ""),
            "date": headers.get("date", ""),
            "snippet": msg.get("snippet", ""),
            "body": body[:2000] if body else "",
            "labels": msg.get("labelIds", []),
        }

    def _decode_base64(self, data: str) -> str:
        try:
            padded = data + "=" * (4 - len(data) % 4)
            return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
        except Exception:
            return ""

    def _create_message(self, to: str, subject: str, body: str) -> dict[str, Any]:
        message = MIMEText(body)
        message["to"] = to
        message["subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        return {"raw": raw}

    def _create_reply_message(
        self, to: str, subject: str, body: str, thread_id: str
    ) -> dict[str, Any]:
        message = MIMEText(body)
        message["to"] = to
        message["subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        return {"raw": raw, "threadId": thread_id}

    async def send_message(
        self, to: str, subject: str, body: str
    ) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()
        try:
            msg = self._create_message(to, subject, body)

            def _sync_send() -> Any:
                return (
                    service.users()
                    .messages()
                    .send(userId="me", body=msg)
                    .execute()
                )

            result = await asyncio.to_thread(_sync_send)
            logger.info("Email sent to %s: %s", to, result.get("id", ""))
            return result
        except Exception as e:
            logger.error("Failed to send email: %s", e)
            raise

    async def create_draft(
        self, to: str, subject: str, body: str
    ) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()
        try:
            msg = self._create_message(to, subject, body)

            def _sync_draft() -> Any:
                return (
                    service.users()
                    .drafts()
                    .create(userId="me", body={"message": msg})
                    .execute()
                )

            result = await asyncio.to_thread(_sync_draft)
            logger.info("Draft created for %s", to)
            return result
        except Exception as e:
            logger.error("Failed to create draft: %s", e)
            raise

    async def reply_to_message(
        self, message_id: str, body: str, thread_id: str
    ) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()
        try:
            original = await self.get_message(message_id)
            to = original.get("from", "")
            subject = original.get("subject", "")
            if not subject.startswith("Re:"):
                subject = f"Re: {subject}"

            msg = self._create_reply_message(to, subject, body, thread_id)

            def _sync_reply() -> Any:
                return (
                    service.users()
                    .messages()
                    .send(userId="me", body=msg)
                    .execute()
                )

            result = await asyncio.to_thread(_sync_reply)
            logger.info("Reply sent to %s", to)
            return result
        except Exception as e:
            logger.error("Failed to reply: %s", e)
            raise

    async def get_unread_count(self) -> int:
        import asyncio

        service = self._ensure_service()
        try:
            def _sync_labels() -> Any:
                return (
                    service.users()
                    .labels()
                    .get(userId="me", id="INBOX")
                    .execute()
                )

            label = await asyncio.to_thread(_sync_labels)
            return label.get("messagesUnread", 0)
        except Exception:
            return 0

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "list")
        if action == "list":
            messages = await self.list_messages(
                kwargs.get("max_results", 10),
                kwargs.get("query"),
            )
            emails = []
            for msg in messages[:5]:
                email_data = await self.get_message(msg["id"])
                emails.append(email_data)
            return {"emails": emails, "count": len(messages)}
        elif action == "send":
            return await self.send_message(
                kwargs.get("to", ""),
                kwargs.get("subject", ""),
                kwargs.get("body", ""),
            )
        elif action == "draft":
            return await self.create_draft(
                kwargs.get("to", ""),
                kwargs.get("subject", ""),
                kwargs.get("body", ""),
            )
        return {"error": f"Unknown action: {action}"}
