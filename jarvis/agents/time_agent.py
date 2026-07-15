from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from jarvis.agents.base import BaseAgent


class TimeAgent(BaseAgent):
    name = "time"
    description = "Gets current time and date information"

    async def get_current_time(self, timezone: Optional[str] = None) -> dict[str, Any]:
        now = datetime.now()
        return {
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day_of_week": now.strftime("%A"),
            "month": now.strftime("%B"),
            "year": now.year,
            "timezone": timezone or "localtime",
            "unix_timestamp": int(now.timestamp()),
        }

    async def convert_timezone(
        self, time_str: str, from_tz: str, to_tz: str
    ) -> dict[str, Any]:
        try:
            import zoneinfo
            from datetime import timedelta

            dt = datetime.fromisoformat(time_str)
            from_zone = zoneinfo.ZoneInfo(from_tz)
            to_zone = zoneinfo.ZoneInfo(to_tz)
            dt_from = dt.replace(tzinfo=from_zone)
            dt_to = dt_from.astimezone(to_zone)
            return {
                "original_time": time_str,
                "from_timezone": from_tz,
                "to_timezone": to_tz,
                "converted_time": dt_to.isoformat(),
            }
        except Exception as e:
            return {"error": f"Timezone conversion failed: {e}"}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "current")
        if action == "current":
            return await self.get_current_time(kwargs.get("timezone"))
        elif action == "convert":
            return await self.convert_timezone(
                kwargs.get("time", ""),
                kwargs.get("from_tz", ""),
                kwargs.get("to_tz", ""),
            )
        return {"error": f"Unknown action: {action}"}

    def get_capabilities(self) -> list[str]:
        return ["time", "date", "timezone"]
