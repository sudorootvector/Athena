from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional
from uuid import uuid4

from jarvis.config.constants import MAX_CONVERSATION_HISTORY
from jarvis.database.connection import DatabaseConnection
from jarvis.database.models import Conversation

logger = logging.getLogger("jarvis.memory")


class ConversationMemory:
    def __init__(self, db: DatabaseConnection) -> None:
        self.db = db
        self._session_id: str = str(uuid4())

    @property
    def session_id(self) -> str:
        return self._session_id

    def add_message(self, role: str, content: str) -> Conversation:
        conv = Conversation(
            session_id=self._session_id,
            role=role,
            content=content,
            timestamp=datetime.now(),
        )
        try:
            self.db.execute(
                "INSERT INTO conversations (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (conv.session_id, conv.role, conv.content, conv.timestamp.isoformat()),
            )
            self.db.commit()
        except Exception as e:
            logger.error("Failed to store conversation: %s", e)
        return conv

    def get_history(
        self, limit: int = MAX_CONVERSATION_HISTORY
    ) -> list[Conversation]:
        try:
            rows = self.db.fetchall(
                """SELECT * FROM conversations
                   WHERE session_id = ?
                   ORDER BY timestamp DESC
                   LIMIT ?""",
                (self._session_id, limit),
            )
            return [Conversation.from_row(row) for row in reversed(rows)]
        except Exception as e:
            logger.error("Failed to get conversation history: %s", e)
            return []

    def get_all_sessions(self) -> list[str]:
        try:
            rows = self.db.fetchall(
                "SELECT DISTINCT session_id FROM conversations ORDER BY MAX(timestamp) DESC"
            )
            return [row["session_id"] for row in rows]
        except Exception as e:
            logger.error("Failed to get sessions: %s", e)
            return []

    def switch_session(self, session_id: str) -> None:
        self._session_id = session_id

    def new_session(self) -> str:
        self._session_id = str(uuid4())
        return self._session_id

    def clear_session(self) -> None:
        try:
            self.db.execute(
                "DELETE FROM conversations WHERE session_id = ?",
                (self._session_id,),
            )
            self.db.commit()
        except Exception as e:
            logger.error("Failed to clear session: %s", e)

    def search(self, query: str) -> list[Conversation]:
        try:
            rows = self.db.fetchall(
                "SELECT * FROM conversations WHERE content LIKE ? ORDER BY timestamp DESC LIMIT 20",
                (f"%{query}%",),
            )
            return [Conversation.from_row(row) for row in rows]
        except Exception as e:
            logger.error("Failed to search conversations: %s", e)
            return []

    def get_formatted_history(self, limit: int = 10) -> list[dict[str, str]]:
        conversations = self.get_history(limit)
        return [
            {"role": c.role, "parts": [{"text": c.content}]}
            for c in conversations
        ]
