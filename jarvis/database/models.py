from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Conversation:
    id: Optional[int] = None
    session_id: str = ""
    role: str = ""
    content: str = ""
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

    @classmethod
    def from_row(cls, row) -> "Conversation":
        return cls(
            id=row["id"],
            session_id=row["session_id"],
            role=row["role"],
            content=row["content"],
            timestamp=datetime.fromisoformat(row["timestamp"]) if row["timestamp"] else datetime.now(),
        )


@dataclass
class Memory:
    id: Optional[int] = None
    key: str = ""
    value: str = ""
    category: str = "general"
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "category": self.category,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

    @classmethod
    def from_row(cls, row) -> "Memory":
        return cls(
            id=row["id"],
            key=row["key"],
            value=row["value"],
            category=row["category"],
            timestamp=datetime.fromisoformat(row["timestamp"]) if row["timestamp"] else datetime.now(),
        )


@dataclass
class Reminder:
    id: Optional[int] = None
    text: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    remind_at: Optional[datetime] = None
    completed: bool = False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "text": self.text,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "remind_at": self.remind_at.isoformat() if self.remind_at else None,
            "completed": self.completed,
        }

    @classmethod
    def from_row(cls, row) -> "Reminder":
        return cls(
            id=row["id"],
            text=row["text"],
            created_at=datetime.fromisoformat(row["created_at"]) if row.get("created_at") else datetime.now(),
            remind_at=datetime.fromisoformat(row["remind_at"]) if row.get("remind_at") else None,
            completed=bool(row["completed"]),
        )


@dataclass
class Fact:
    id: Optional[int] = None
    key: str = ""
    value: str = ""
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

    @classmethod
    def from_row(cls, row) -> "Fact":
        return cls(
            id=row["id"],
            key=row["key"],
            value=row["value"],
            timestamp=datetime.fromisoformat(row["timestamp"]) if row["timestamp"] else datetime.now(),
        )


@dataclass
class Cache:
    id: Optional[int] = None
    key: str = ""
    value: str = ""
    expires_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at

    @classmethod
    def from_row(cls, row) -> "Cache":
        return cls(
            id=row["id"],
            key=row["key"],
            value=row["value"],
            expires_at=datetime.fromisoformat(row["expires_at"]) if row.get("expires_at") else None,
            created_at=datetime.fromisoformat(row["created_at"]) if row.get("created_at") else datetime.now(),
        )
