from __future__ import annotations

import logging
from typing import Any, Optional

from jarvis.agents.base import BaseAgent
from jarvis.google.gmail import GmailService

logger = logging.getLogger("jarvis.agents")


class EmailAgent(BaseAgent):
    name = "email"
    description = "Manages Gmail emails"

    def __init__(self) -> None:
        self.service: Optional[GmailService] = None

    def _ensure_service(self) -> None:
        if self.service is None:
            self.service = GmailService()

    async def get_emails(
        self,
        max_results: int = 10,
        query: Optional[str] = None,
        label_ids: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            messages = await self.service.list_messages(
                max_results=max_results,
                query=query,
                label_ids=label_ids or ["INBOX"],
            )

            emails = []
            for msg in messages:
                email_data = await self.service.get_message(msg["id"])
                emails.append({
                    "id": msg["id"],
                    "thread_id": msg.get("threadId", ""),
                    "subject": email_data.get("subject", "No Subject"),
                    "from": email_data.get("from", "Unknown"),
                    "snippet": email_data.get("snippet", ""),
                    "date": email_data.get("date", ""),
                    "unread": "UNREAD" in email_data.get("labels", []),
                })

            return {"emails": emails, "count": len(emails)}
        except Exception as e:
            logger.error("Failed to get emails: %s", e)
            return {"error": str(e), "emails": []}

    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            result = await self.service.send_message(to, subject, body)
            return {
                "success": True,
                "message_id": result.get("id", ""),
                "message": f"Email sent to {to}",
            }
        except Exception as e:
            logger.error("Failed to send email: %s", e)
            return {"success": False, "error": str(e)}

    async def draft_email(
        self,
        to: str,
        subject: str,
        body: str,
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            result = await self.service.create_draft(to, subject, body)
            return {
                "success": True,
                "draft_id": result.get("id", ""),
                "message": f"Draft created for {to}",
            }
        except Exception as e:
            logger.error("Failed to draft email: %s", e)
            return {"success": False, "error": str(e)}

    async def reply_to_email(
        self,
        message_id: str,
        body: str,
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            original = await self.service.get_message(message_id)
            result = await self.service.reply_to_message(
                message_id,
                body,
                original.get("thread_id", ""),
            )
            return {
                "success": True,
                "message_id": result.get("id", ""),
                "message": "Reply sent successfully",
            }
        except Exception as e:
            logger.error("Failed to reply to email: %s", e)
            return {"success": False, "error": str(e)}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "list")
        if action == "list":
            return await self.get_emails(
                kwargs.get("max_results", 10),
                kwargs.get("query"),
            )
        elif action == "send":
            return await self.send_email(
                kwargs.get("to", ""),
                kwargs.get("subject", ""),
                kwargs.get("body", ""),
            )
        elif action == "draft":
            return await self.draft_email(
                kwargs.get("to", ""),
                kwargs.get("subject", ""),
                kwargs.get("body", ""),
            )
        elif action == "reply":
            return await self.reply_to_email(
                kwargs.get("message_id", ""),
                kwargs.get("body", ""),
            )
        return {"error": f"Unknown action: {action}"}

    def get_capabilities(self) -> list[str]:
        return ["email", "gmail", "send", "inbox", "draft"]
