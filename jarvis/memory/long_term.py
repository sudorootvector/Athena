from __future__ import annotations

import logging
from typing import Any, Optional

from jarvis.database.connection import DatabaseConnection
from jarvis.database.models import Fact, Memory

logger = logging.getLogger("jarvis.memory")


class LongTermMemory:
    def __init__(self, db: DatabaseConnection) -> None:
        self.db = db

    def remember(self, key: str, value: str, category: str = "general") -> None:
        try:
            existing = self.db.fetchone(
                "SELECT id FROM memories WHERE key = ?", (key,)
            )
            if existing:
                self.db.execute(
                    "UPDATE memories SET value = ?, category = ?, timestamp = datetime('now') WHERE key = ?",
                    (value, category, key),
                )
            else:
                self.db.execute(
                    "INSERT INTO memories (key, value, category) VALUES (?, ?, ?)",
                    (key, value, category),
                )
            self.db.commit()
            logger.debug("Remembered: %s = %s", key, value)
        except Exception as e:
            logger.error("Failed to remember fact '%s': %s", key, e)

    def forget(self, key: str) -> bool:
        try:
            cursor = self.db.execute("DELETE FROM memories WHERE key = ?", (key,))
            self.db.commit()
            deleted = cursor.rowcount > 0
            if deleted:
                logger.debug("Forgot: %s", key)
            return deleted
        except Exception as e:
            logger.error("Failed to forget '%s': %s", key, e)
            return False

    def recall(self, key: str) -> Optional[str]:
        try:
            row = self.db.fetchone(
                "SELECT value FROM memories WHERE key = ?", (key,)
            )
            return row["value"] if row else None
        except Exception as e:
            logger.error("Failed to recall '%s': %s", key, e)
            return None

    def search(self, query: str) -> list[Memory]:
        try:
            rows = self.db.fetchall(
                "SELECT * FROM memories WHERE key LIKE ? OR value LIKE ? OR category LIKE ?",
                (f"%{query}%", f"%{query}%", f"%{query}%"),
            )
            return [Memory.from_row(row) for row in rows]
        except Exception as e:
            logger.error("Failed to search memories: %s", e)
            return []

    def get_all(self) -> list[Memory]:
        try:
            rows = self.db.fetchall(
                "SELECT * FROM memories ORDER BY timestamp DESC"
            )
            return [Memory.from_row(row) for row in rows]
        except Exception as e:
            logger.error("Failed to get all memories: %s", e)
            return []

    def get_by_category(self, category: str) -> list[Memory]:
        try:
            rows = self.db.fetchall(
                "SELECT * FROM memories WHERE category = ? ORDER BY timestamp DESC",
                (category,),
            )
            return [Memory.from_row(row) for row in rows]
        except Exception as e:
            logger.error("Failed to get memories by category: %s", e)
            return []

    def store_fact(self, key: str, value: str) -> None:
        try:
            existing = self.db.fetchone(
                "SELECT id FROM facts WHERE key = ?", (key,)
            )
            if existing:
                self.db.execute(
                    "UPDATE facts SET value = ?, timestamp = datetime('now') WHERE key = ?",
                    (value, key),
                )
            else:
                self.db.execute(
                    "INSERT INTO facts (key, value) VALUES (?, ?)", (key, value)
                )
            self.db.commit()
        except Exception as e:
            logger.error("Failed to store fact: %s", e)

    def get_fact(self, key: str) -> Optional[str]:
        try:
            row = self.db.fetchone(
                "SELECT value FROM facts WHERE key = ?", (key,)
            )
            return row["value"] if row else None
        except Exception as e:
            logger.error("Failed to get fact: %s", e)
            return None

    def remove_fact(self, key: str) -> bool:
        try:
            cursor = self.db.execute(
                "DELETE FROM facts WHERE key = ?", (key,)
            )
            self.db.commit()
            return cursor.rowcount > 0
        except Exception as e:
            logger.error("Failed to remove fact: %s", e)
            return False
