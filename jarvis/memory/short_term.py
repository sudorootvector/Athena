from __future__ import annotations

from collections import deque
from typing import Any, Optional

from jarvis.config.constants import MAX_SHORT_TERM_MEMORY


class ShortTermMemory:
    def __init__(self, max_size: int = MAX_SHORT_TERM_MEMORY) -> None:
        self._items: deque[dict[str, Any]] = deque(maxlen=max_size)

    def add(self, item: dict[str, Any]) -> None:
        self._items.append(item)

    def get_recent(self, n: int = 10) -> list[dict[str, Any]]:
        return list(self._items)[-n:]

    def search(self, query: str) -> list[dict[str, Any]]:
        query_lower = query.lower()
        return [
            item
            for item in self._items
            if query_lower in str(item.get("content", "")).lower()
            or query_lower in str(item.get("key", "")).lower()
        ]

    def clear(self) -> None:
        self._items.clear()

    @property
    def size(self) -> int:
        return len(self._items)

    @property
    def is_full(self) -> bool:
        return len(self._items) >= self._items.maxlen

    def get_all(self) -> list[dict[str, Any]]:
        return list(self._items)
