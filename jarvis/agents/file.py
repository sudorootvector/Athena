from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Optional

from jarvis.agents.base import BaseAgent

logger = logging.getLogger("jarvis.agents")


class FileAgent(BaseAgent):
    name = "file"
    description = "Manages file operations"

    async def list_files(
        self, path: str, pattern: Optional[str] = None
    ) -> dict[str, Any]:
        try:
            base_path = Path(path).expanduser().resolve()
            if not base_path.exists():
                return {"error": f"Path does not exist: {path}", "files": []}
            if not base_path.is_dir():
                return {"error": f"Not a directory: {path}", "files": []}

            if pattern:
                files = list(base_path.glob(pattern))
            else:
                files = list(base_path.iterdir())

            file_list = []
            for f in files:
                try:
                    stat = f.stat()
                    file_list.append({
                        "name": f.name,
                        "path": str(f),
                        "type": "directory" if f.is_dir() else "file",
                        "size": stat.st_size,
                        "modified": stat.st_mtime,
                    })
                except PermissionError:
                    file_list.append({
                        "name": f.name,
                        "path": str(f),
                        "type": "unknown",
                        "size": 0,
                        "modified": 0,
                    })

            return {
                "path": str(base_path),
                "files": sorted(file_list, key=lambda x: (x["type"] != "directory", x["name"])),
                "count": len(file_list),
            }
        except Exception as e:
            logger.error("Failed to list files: %s", e)
            return {"error": str(e), "files": []}

    async def search_files(self, query: str, path: str = str(Path.home())) -> dict[str, Any]:
        try:
            base_path = Path(path).expanduser().resolve()
            if not base_path.exists():
                return {"error": f"Path does not exist: {path}", "files": []}

            matches = list(base_path.rglob(f"*{query}*"))
            matches = matches[:50]

            file_list = []
            for f in matches:
                try:
                    file_list.append({
                        "name": f.name,
                        "path": str(f),
                        "type": "directory" if f.is_dir() else "file",
                    })
                except PermissionError:
                    continue

            return {
                "query": query,
                "files": sorted(file_list, key=lambda x: x["path"]),
                "count": len(file_list),
            }
        except Exception as e:
            logger.error("Failed to search files: %s", e)
            return {"error": str(e), "files": []}

    async def read_file(self, path: str, max_lines: int = 100) -> dict[str, Any]:
        try:
            file_path = Path(path).expanduser().resolve()
            if not file_path.exists():
                return {"error": f"File not found: {path}"}
            if not file_path.is_file():
                return {"error": f"Not a file: {path}"}

            if file_path.stat().st_size > 10 * 1024 * 1024:
                return {"error": "File too large to read (>10MB)"}

            content_lines = []
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                for i, line in enumerate(f):
                    if i >= max_lines:
                        content_lines.append(f"... (truncated at {max_lines} lines)")
                        break
                    content_lines.append(line.rstrip("\n"))

            return {
                "path": str(file_path),
                "content": "\n".join(content_lines),
                "line_count": len(content_lines),
                "truncated": len(content_lines) >= max_lines,
            }
        except PermissionError:
            return {"error": f"Permission denied: {path}"}
        except Exception as e:
            logger.error("Failed to read file: %s", e)
            return {"error": str(e)}

    async def get_file_info(self, path: str) -> dict[str, Any]:
        try:
            file_path = Path(path).expanduser().resolve()
            if not file_path.exists():
                return {"error": f"Path does not exist: {path}"}

            stat = file_path.stat()
            return {
                "name": file_path.name,
                "path": str(file_path),
                "type": "directory" if file_path.is_dir() else "file",
                "size": stat.st_size,
                "permissions": oct(stat.st_mode)[-3:],
                "modified": stat.st_mtime,
                "created": stat.st_ctime,
                "owner": stat.st_uid,
            }
        except Exception as e:
            logger.error("Failed to get file info: %s", e)
            return {"error": str(e)}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "list")
        if action == "list":
            return await self.list_files(
                kwargs.get("path", kwargs.get("input", ".")),
                kwargs.get("pattern"),
            )
        elif action == "search":
            return await self.search_files(
                kwargs.get("query", kwargs.get("input", "")),
                kwargs.get("path", str(Path.home())),
            )
        elif action == "read":
            return await self.read_file(
                kwargs.get("path", kwargs.get("input", "")),
                kwargs.get("max_lines", 100),
            )
        elif action == "info":
            return await self.get_file_info(
                kwargs.get("path", kwargs.get("input", ""))
            )
        return {"error": f"Unknown action: {action}"}

    def get_capabilities(self) -> list[str]:
        return ["files", "search", "read", "list_directory"]
