from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional

from jarvis.agents.base import BaseAgent
from jarvis.database.connection import DatabaseConnection
from jarvis.database.models import Reminder

logger = logging.getLogger("jarvis.agents")


class ReminderAgent(BaseAgent):
    name = "reminder"
    description = "Manages reminders"

    def __init__(self, db: Optional[DatabaseConnection] = None) -> None:
        self.db = db or DatabaseConnection.get_instance()

    async def set_reminder(self, text: str, remind_at: str) -> dict[str, Any]:
        try:
            remind_dt = datetime.fromisoformat(remind_at)
            self.db.execute(
                "INSERT INTO reminders (text, remind_at) VALUES (?, ?)",
                (text, remind_dt.isoformat()),
            )
            self.db.commit()
            return {
                "success": True,
                "message": f"Reminder set for {remind_dt.strftime('%Y-%m-%d %H:%M')}",
                "text": text,
                "remind_at": remind_at,
            }
        except Exception as e:
            logger.error("Failed to set reminder: %s", e)
            return {"success": False, "error": str(e)}

    async def get_reminders(self) -> dict[str, Any]:
        try:
            rows = self.db.fetchall(
                "SELECT * FROM reminders WHERE completed = 0 ORDER BY remind_at ASC"
            )
            reminders = [Reminder.from_row(row) for row in rows]
            return {
                "success": True,
                "reminders": [
                    {"id": r.id, "text": r.text, "remind_at": r.remind_at.isoformat() if r.remind_at else None}
                    for r in reminders
                ],
                "count": len(reminders),
            }
        except Exception as e:
            logger.error("Failed to get reminders: %s", e)
            return {"success": False, "error": str(e), "reminders": []}

    async def delete_reminder(self, reminder_id: int) -> dict[str, Any]:
        try:
            self.db.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
            self.db.commit()
            return {"success": True, "message": f"Reminder {reminder_id} deleted"}
        except Exception as e:
            logger.error("Failed to delete reminder: %s", e)
            return {"success": False, "error": str(e)}

    async def check_due_reminders(self) -> list[dict[str, Any]]:
        try:
            now = datetime.now().isoformat()
            rows = self.db.fetchall(
                "SELECT * FROM reminders WHERE completed = 0 AND remind_at <= ?",
                (now,),
            )
            due = []
            for row in rows:
                reminder = Reminder.from_row(row)
                due.append({"id": reminder.id, "text": reminder.text})
                self.db.execute(
                    "UPDATE reminders SET completed = 1 WHERE id = ?",
                    (reminder.id,),
                )
            self.db.commit()
            return due
        except Exception as e:
            logger.error("Failed to check reminders: %s", e)
            return []

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "list")
        if action == "set":
            return await self.set_reminder(
                kwargs.get("text", kwargs.get("input", "")),
                kwargs.get("remind_at", kwargs.get("time", "")),
            )
        elif action == "list":
            return await self.get_reminders()
        elif action == "delete":
            return await self.delete_reminder(kwargs.get("reminder_id", 0))
        return {"error": f"Unknown action: {action}"}

    def get_capabilities(self) -> list[str]:
        return ["reminder", "alarm", "notify"]
