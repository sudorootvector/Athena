from __future__ import annotations

import asyncio
import functools
import re
from datetime import datetime
from typing import Any, Callable, Optional, TypeVar

T = TypeVar("T")


def format_timestamp(ts: Optional[datetime] = None) -> str:
    if ts is None:
        ts = datetime.now()
    return ts.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 500) -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def sanitize_input(text: str) -> str:
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    return cleaned.strip()


def async_retry(
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,),
) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            current_delay = delay
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff
            raise last_exception  # type: ignore

        return wrapper

    return decorator


def escape_markdown(text: str) -> str:
    chars = r"\_*[]()~`>#+-=|{}.!"
    return "".join(f"\\{c}" if c in chars else c for c in text)


def parse_duration(text: str) -> Optional[int]:
    text = text.strip().lower()
    patterns = [
        (r"(\d+)\s*min(?:ute)?s?", lambda m: int(m.group(1)) * 60),
        (r"(\d+)\s*hr?(?:s)?", lambda m: int(m.group(1)) * 3600),
        (r"(\d+)\s*sec(?:ond)?s?", lambda m: int(m.group(1))),
    ]
    for pattern, handler in patterns:
        match = re.match(pattern, text)
        if match:
            return handler(match)
    return None
