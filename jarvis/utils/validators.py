from __future__ import annotations

import re
from typing import Optional

from jarvis.config.constants import CONFIRMATION_REQUIRED_ACTIONS


def validate_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def validate_command(command: str) -> tuple[bool, Optional[str]]:
    dangerous_patterns = [
        (r"\brm\s+-rf\s*/", "Recursive root deletion detected"),
        (r"\bmkfs\.", "Filesystem format detected"),
        (r"\bdd\s+if=", "DD command detected"),
        (r">\s*/dev/", "Device write detected"),
        (r":\(\)\s*\{", "Fork bomb detected"),
        (r"\bchmod\s+777\s+/", "Insecure permissions on root"),
        (r"\bwget\s+.*\|", "Pipe from wget detected"),
        (r"\bcurl\s+.*\|", "Pipe from curl detected"),
        (r"\bsudo\s+", "Sudo command detected"),
        (r"\brm\s+-rf\s+~\b", "Home directory deletion"),
    ]
    for pattern, reason in dangerous_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            return False, reason
    return True, None


def confirm_action(action_type: str) -> bool:
    return action_type in CONFIRMATION_REQUIRED_ACTIONS


def validate_path(path: str) -> tuple[bool, Optional[str]]:
    if ".." in path.split("/"):
        return False, "Path traversal detected"
    if re.search(r"[\x00-\x1f\x7f]", path):
        return False, "Invalid characters in path"
    return True, None


def sanitize_filename(name: str) -> str:
    return re.sub(r'[^\w\s.-]', "", name).strip()
