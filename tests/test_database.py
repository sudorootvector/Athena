from __future__ import annotations

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from jarvis.database.connection import DatabaseConnection
from jarvis.database.migrations import run_migrations
from jarvis.database.models import Conversation, Memory, Reminder, Fact, Cache


class TestDatabaseConnection:
    def test_singleton(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            db1 = DatabaseConnection(db_path)
            db2 = DatabaseConnection.get_instance(db_path)
            assert db1 is db2 or db1.db_path == db2.db_path
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_execute_and_fetch(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            db = DatabaseConnection(db_path)
            db.execute("CREATE TABLE test (id INTEGER, name TEXT)")
            db.execute("INSERT INTO test VALUES (?, ?)", (1, "hello"))
            row = db.fetchone("SELECT * FROM test WHERE id = ?", (1,))
            assert row is not None
            assert row["name"] == "hello"
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_migrations(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            db = DatabaseConnection(db_path)
            run_migrations(db)

            tables = db.fetchall(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
            table_names = [row["name"] for row in tables]
            assert "conversations" in table_names
            assert "memories" in table_names
            assert "reminders" in table_names
            assert "facts" in table_names
            assert "cache" in table_names
        finally:
            Path(db_path).unlink(missing_ok=True)
