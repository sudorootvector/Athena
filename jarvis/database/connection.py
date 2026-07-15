from __future__ import annotations

import sqlite3
import threading
from pathlib import Path
from typing import Any, Optional


class DatabaseConnection:
    _instance: Optional["DatabaseConnection"] = None
    _lock = threading.Lock()

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._local = threading.local()
        self._init_connection()

    def _init_connection(self) -> None:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA cache_size=-8000")
        self._local.conn = conn

    @property
    def conn(self) -> sqlite3.Connection:
        if not hasattr(self._local, "conn") or self._local.conn is None:
            self._init_connection()
        return self._local.conn

    @classmethod
    def get_instance(cls, db_path: Optional[str | Path] = None) -> "DatabaseConnection":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    if db_path is None:
                        from jarvis.config import settings

                        db_path = settings.database_path
                    cls._instance = cls(db_path)
        return cls._instance

    def execute(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> sqlite3.Cursor:
        return self.conn.execute(query, params)

    def executescript(self, script: str) -> None:
        self.conn.executescript(script)

    def executemany(
        self, query: str, params: list[tuple[Any, ...]]
    ) -> sqlite3.Cursor:
        return self.conn.executemany(query, params)

    def fetchone(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> Optional[sqlite3.Row]:
        cursor = self.conn.execute(query, params)
        return cursor.fetchone()

    def fetchall(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> list[sqlite3.Row]:
        cursor = self.conn.execute(query, params)
        return cursor.fetchall()

    def commit(self) -> None:
        self.conn.commit()

    def close(self) -> None:
        if hasattr(self._local, "conn") and self._local.conn:
            self._local.conn.close()
            self._local.conn = None

    def __enter__(self) -> "DatabaseConnection":
        return self

    def __exit__(self, *args: Any) -> None:
        self.commit()
