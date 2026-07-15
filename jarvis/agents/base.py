from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    name: str = "base"
    description: str = "Base agent class"

    @abstractmethod
    async def run(self, **kwargs: Any) -> dict[str, Any]:
        pass

    def get_capabilities(self) -> list[str]:
        return []

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}: {self.name}>"
