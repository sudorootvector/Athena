from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional

from jarvis.google.auth import GoogleAuth

logger = logging.getLogger("jarvis.google")


class GoogleCalendarService:
    def __init__(self) -> None:
        self.auth = GoogleAuth()
        self.service: Optional[Any] = None

    def _ensure_service(self) -> Any:
        if self.service is not None:
            return self.service

        creds = self.auth.get_credentials()
        if not creds:
            if not self.auth.authenticate():
                raise RuntimeError("Calendar authentication failed")
            creds = self.auth.get_credentials()

        self.service = GoogleAuth.get_service("calendar", "v3", creds)
        return self.service

    async def list_events(
        self,
        time_min: Optional[str] = None,
        time_max: Optional[str] = None,
        max_results: int = 10,
        calendar_id: str = "primary",
    ) -> list[dict[str, Any]]:
        import asyncio

        service = self._ensure_service()

        if not time_min:
            time_min = datetime.now().isoformat()

        try:
            def _sync_list() -> Any:
                return (
                    service.events()
                    .list(
                        calendarId=calendar_id,
                        timeMin=time_min,
                        timeMax=time_max,
                        maxResults=max_results,
                        singleEvents=True,
                        orderBy="startTime",
                    )
                    .execute()
                )

            result = await asyncio.to_thread(_sync_list)
            events = result.get("items", [])

            formatted = []
            for event in events:
                start = event.get("start", {})
                end = event.get("end", {})
                formatted.append({
                    "id": event.get("id", ""),
                    "summary": event.get("summary", "No title"),
                    "description": event.get("description", ""),
                    "start": start.get("dateTime", start.get("date", "")),
                    "end": end.get("dateTime", end.get("date", "")),
                    "location": event.get("location", ""),
                    "organizer": event.get("organizer", {}).get("email", ""),
                    "html_link": event.get("htmlLink", ""),
                })

            return formatted
        except Exception as e:
            logger.error("Failed to list calendar events: %s", e)
            raise

    async def create_event(
        self,
        summary: str,
        description: str = "",
        start_time: str = "",
        end_time: str = "",
        timezone: str = "Asia/Kolkata",
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()

        event_body = {
            "summary": summary,
            "description": description,
            "start": {
                "dateTime": start_time,
                "timeZone": timezone,
            },
            "end": {
                "dateTime": end_time,
                "timeZone": timezone,
            },
        }

        try:
            def _sync_create() -> Any:
                return (
                    service.events()
                    .insert(calendarId=calendar_id, body=event_body)
                    .execute()
                )

            event = await asyncio.to_thread(_sync_create)
            logger.info("Calendar event created: %s", summary)
            return {
                "id": event.get("id", ""),
                "summary": event.get("summary", ""),
                "start": start_time,
                "end": end_time,
                "html_link": event.get("htmlLink", ""),
            }
        except Exception as e:
            logger.error("Failed to create calendar event: %s", e)
            raise

    async def update_event(
        self,
        event_id: str,
        updates: dict[str, Any],
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()

        try:
            def _sync_update() -> Any:
                return (
                    service.events()
                    .patch(
                        calendarId=calendar_id,
                        eventId=event_id,
                        body=updates,
                    )
                    .execute()
                )

            event = await asyncio.to_thread(_sync_update)
            logger.info("Calendar event updated: %s", event_id)
            return {
                "id": event.get("id", ""),
                "summary": event.get("summary", ""),
                "html_link": event.get("htmlLink", ""),
            }
        except Exception as e:
            logger.error("Failed to update calendar event: %s", e)
            raise

    async def delete_event(
        self,
        event_id: str,
        calendar_id: str = "primary",
    ) -> bool:
        import asyncio

        service = self._ensure_service()

        try:
            def _sync_delete() -> None:
                service.events().delete(
                    calendarId=calendar_id, eventId=event_id
                ).execute()

            await asyncio.to_thread(_sync_delete)
            logger.info("Calendar event deleted: %s", event_id)
            return True
        except Exception as e:
            logger.error("Failed to delete calendar event: %s", e)
            raise

    async def get_event(
        self,
        event_id: str,
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        import asyncio

        service = self._ensure_service()

        try:
            def _sync_get() -> Any:
                return (
                    service.events()
                    .get(calendarId=calendar_id, eventId=event_id)
                    .execute()
                )

            return await asyncio.to_thread(_sync_get)
        except Exception as e:
            logger.error("Failed to get event: %s", e)
            raise

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "list")
        if action == "list":
            events = await self.list_events(
                kwargs.get("time_min"),
                kwargs.get("time_max"),
                kwargs.get("max_results", 10),
            )
            return {"events": events}
        elif action == "create":
            return await self.create_event(
                kwargs.get("summary", ""),
                kwargs.get("description", ""),
                kwargs.get("start_time", ""),
                kwargs.get("end_time", ""),
            )
        elif action == "delete":
            return await self.delete_event(kwargs.get("event_id", ""))
        return {"error": f"Unknown action: {action}"}
