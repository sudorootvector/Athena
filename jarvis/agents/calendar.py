from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Optional

from jarvis.agents.base import BaseAgent
from jarvis.google.calendar import GoogleCalendarService
from jarvis.utils.logger import get_logger

logger = get_logger("jarvis.agents")


class CalendarAgent(BaseAgent):
    name = "calendar"
    description = "Manages Google Calendar events"

    def __init__(self) -> None:
        self.service: Optional[GoogleCalendarService] = None

    def _ensure_service(self) -> None:
        if self.service is None:
            self.service = GoogleCalendarService()

    async def get_events(
        self,
        date: Optional[str] = None,
        max_results: int = 10,
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            target_date = datetime.fromisoformat(date) if date else datetime.now()
            time_min = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
            time_max = time_min + timedelta(days=1)

            events = await self.service.list_events(
                time_min=time_min.isoformat(),
                time_max=time_max.isoformat(),
                max_results=max_results,
            )
            return {"events": events, "date": target_date.strftime("%Y-%m-%d")}
        except Exception as e:
            logger.error("Failed to get calendar events: %s", e)
            return {"error": str(e), "events": []}

    async def create_event(
        self,
        summary: str,
        date: str,
        start_time: str,
        end_time: str,
        description: str = "",
        timezone: str = "Asia/Kolkata",
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            start_datetime = f"{date}T{start_time}:00"
            end_datetime = f"{date}T{end_time}:00"

            event = await self.service.create_event(
                summary=summary,
                description=description,
                start_time=start_datetime,
                end_time=end_datetime,
                timezone=timezone,
            )
            return {
                "success": True,
                "event": event,
                "message": f"Event '{summary}' created successfully",
            }
        except Exception as e:
            logger.error("Failed to create event: %s", e)
            return {"success": False, "error": str(e)}

    async def update_event(
        self,
        event_id: str,
        summary: Optional[str] = None,
        date: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
    ) -> dict[str, Any]:
        self._ensure_service()
        try:
            update_body = {}
            if summary:
                update_body["summary"] = summary
            if date and start_time:
                update_body["start"] = {"dateTime": f"{date}T{start_time}:00", "timeZone": "Asia/Kolkata"}
            if date and end_time:
                update_body["end"] = {"dateTime": f"{date}T{end_time}:00", "timeZone": "Asia/Kolkata"}

            event = await self.service.update_event(event_id, update_body)
            return {"success": True, "event": event, "message": "Event updated successfully"}
        except Exception as e:
            logger.error("Failed to update event: %s", e)
            return {"success": False, "error": str(e)}

    async def delete_event(self, event_id: str) -> dict[str, Any]:
        self._ensure_service()
        try:
            await self.service.delete_event(event_id)
            return {"success": True, "message": "Event deleted successfully"}
        except Exception as e:
            logger.error("Failed to delete event: %s", e)
            return {"success": False, "error": str(e)}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "list")
        if action == "list":
            return await self.get_events(kwargs.get("date"), kwargs.get("max_results", 10))
        elif action == "create":
            return await self.create_event(
                kwargs.get("summary", ""),
                kwargs.get("date", ""),
                kwargs.get("start_time", ""),
                kwargs.get("end_time", ""),
                kwargs.get("description", ""),
            )
        elif action == "update":
            return await self.update_event(
                kwargs.get("event_id", ""),
                kwargs.get("summary"),
                kwargs.get("date"),
                kwargs.get("start_time"),
                kwargs.get("end_time"),
            )
        elif action == "delete":
            return await self.delete_event(kwargs.get("event_id", ""))
        return {"error": f"Unknown action: {action}"}

    def get_capabilities(self) -> list[str]:
        return ["calendar", "events", "schedule"]
