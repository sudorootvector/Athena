from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from jarvis.memory.short_term import ShortTermMemory
from jarvis.memory.long_term import LongTermMemory
from jarvis.memory.conversation import ConversationMemory


class TestShortTermMemory:
    def test_add_and_get(self) -> None:
        memory = ShortTermMemory(max_size=10)
        memory.add({"role": "user", "content": "Hello"})
        recent = memory.get_recent(1)
        assert len(recent) == 1
        assert recent[0]["content"] == "Hello"

    def test_max_size(self) -> None:
        memory = ShortTermMemory(max_size=3)
        for i in range(5):
            memory.add({"content": str(i)})
        assert memory.size == 3

    def test_search(self) -> None:
        memory = ShortTermMemory(max_size=10)
        memory.add({"content": "Hello world"})
        memory.add({"content": "Goodbye world"})
        results = memory.search("Hello")
        assert len(results) == 1

    def test_clear(self) -> None:
        memory = ShortTermMemory(max_size=10)
        memory.add({"content": "test"})
        memory.clear()
        assert memory.size == 0


class TestLongTermMemory:
    def test_remember_and_recall(self, mock_db) -> None:
        mock_db.fetchone.return_value = None
        memory = LongTermMemory(mock_db)
        memory.remember("name", "John")
        mock_db.execute.assert_called()

    def test_forget(self, mock_db) -> None:
        mock_db.execute.return_value.rowcount = 1
        memory = LongTermMemory(mock_db)
        result = memory.forget("name")
        assert result is True

    def test_search(self, mock_db) -> None:
        mock_db.fetchall.return_value = []
        memory = LongTermMemory(mock_db)
        results = memory.search("test")
        assert len(results) == 0


class TestConversationMemory:
    def test_add_message(self, mock_db) -> None:
        memory = ConversationMemory(mock_db)
        conv = memory.add_message("user", "Hello")
        assert conv.role == "user"
        assert conv.content == "Hello"

    def test_session_management(self, mock_db) -> None:
        memory = ConversationMemory(mock_db)
        session_id = memory.session_id
        assert session_id is not None

        new_id = memory.new_session()
        assert new_id != session_id
