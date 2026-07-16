from __future__ import annotations

import asyncio
import fcntl
import json
import logging
import os
import pty
import signal
import struct
import termios
import time
import uuid
from collections import OrderedDict
from typing import Any, AsyncGenerator

import httpx
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from openai import OpenAI
from pydantic import BaseModel

from jarvis.config import settings
from jarvis.database.connection import DatabaseConnection
from jarvis.database.migrations import run_migrations
from jarvis.memory.conversation import ConversationMemory
from jarvis.memory.short_term import ShortTermMemory
from jarvis.tools.function_tools import register_all_tools
from jarvis.tools.tool_registry import ToolRegistry
from jarvis.utils.helpers import sanitize_input

logger = logging.getLogger("jarvis.web")

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


class NullRenderer:
    def __getattr__(self, name: str) -> Any:
        return lambda *args, **kwargs: None


class WebAgent:
    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        db_path = settings.database_path.replace(".db", f"_{session_id[:8]}.db")
        self.db = DatabaseConnection.get_instance(db_path)
        run_migrations(self.db)
        self.conv_memory = ConversationMemory(self.db)
        self.short_memory = ShortTermMemory()
        self.renderer = NullRenderer()
        self.tool_registry = ToolRegistry()
        self._initialized = False

    async def ensure_initialized(self) -> None:
        if self._initialized:
            return
        self.client = OpenAI(
            api_key="ollama",
            base_url=f"{settings.ollama_host}/v1",
            http_client=httpx.Client(timeout=httpx.Timeout(300.0, connect=10.0)),
        )
        register_all_tools(self.tool_registry)
        self._initialized = True
        logger.debug("WebAgent %s initialized", self.session_id[:8])

    async def process(self, user_input: str) -> str:
        await self.ensure_initialized()
        user_input = sanitize_input(user_input)
        if not user_input:
            return "I didn't catch that. Could you repeat?"
        self.conv_memory.add_message("user", user_input)
        self.short_memory.add({"role": "user", "content": user_input})
        history = self.conv_memory.get_formatted_history(limit=20)
        response = await self._run_llm(user_input, history)
        self.conv_memory.add_message("assistant", response)
        self.short_memory.add({"role": "assistant", "content": response})
        return response

    async def _run_llm(self, user_input: str, history: list[dict[str, Any]]) -> str:
        tools = self.tool_registry.list_tools()
        sys_parts = [
            "You are Athena, an AI control system for Arch Linux.",
            "You have access to tools. When you need one, output a JSON block:",
            "```tool",
            '{"name": "tool_name", "arguments": {"key": "value"}}',
            "```",
        ]
        if tools:
            sys_parts.append("\nAvailable tools:")
            for t in tools:
                sys_parts.append(f"- {t['name']}: {t['description']}")

        messages: list[dict[str, str]] = [
            {"role": "system", "content": "\n".join(sys_parts)},
        ]
        for msg in history:
            role = msg.get("role", "user")
            content = msg.get("parts", [{}])[0].get("text", "")
            if content:
                messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": f"{user_input}\n\nRespond conversationally unless a tool is needed."})

        max_turns = 10
        for turn in range(max_turns):
            try:
                raw = self.client.chat.completions.create(
                    model=settings.ollama_model,
                    messages=messages,
                    max_tokens=settings.max_tokens,
                    temperature=settings.temperature,
                )
                content = raw.choices[0].message.content or ""
                if not content:
                    return "I couldn't generate a response."

                tool_calls = self._parse_tool_calls(content)
                if not tool_calls:
                    return self._strip_tool_blocks(content) or content

                for tc in tool_calls:
                    func_name = tc.get("name", "")
                    func_args = tc.get("arguments", {})
                    result = await self.tool_registry.execute(func_name, **func_args)
                    result_str = json.dumps(result, default=str)[:4000]
                    messages.append({
                        "role": "user",
                        "content": f"Result of {func_name}: {result_str}\n\nRespond naturally.",
                    })
            except Exception as e:
                err_str = str(e).lower()
                if "connect" in err_str or "refused" in err_str:
                    return "Cannot reach Ollama. Make sure `ollama serve` is running."
                if "not found" in err_str or "model" in err_str:
                    return f"Model '{settings.ollama_model}' not found. Pull it with: ollama pull {settings.ollama_model}"
                logger.exception("LLM call failed")
                return f"Error: {e}"
        return "That required too many steps. Try a simpler request."

    def _parse_tool_calls(self, content: str) -> list[dict[str, Any]]:
        import re
        calls = []
        for match in re.findall(r'```tool\s*\n?(.*?)```', content, re.DOTALL):
            try:
                parsed = json.loads(match.strip())
                if isinstance(parsed, dict) and "name" in parsed:
                    calls.append(parsed)
            except json.JSONDecodeError:
                pass
        if not calls:
            for match in re.findall(r'\{[^{}]*"name"[^{}]*"arguments"[^{}]*\}', content, re.DOTALL):
                try:
                    parsed = json.loads(match)
                    if isinstance(parsed, dict) and "name" in parsed:
                        calls.append(parsed)
                except json.JSONDecodeError:
                    pass
        return calls

    def _strip_tool_blocks(self, content: str) -> str:
        import re
        cleaned = re.sub(r'```tool\s*\n?.*?```', "", content, flags=re.DOTALL)
        cleaned = re.sub(r'\n{3,}', "\n\n", cleaned).strip()
        return cleaned

    async def stream_response(self, user_input: str) -> AsyncGenerator[str, None]:
        full = await self.process(user_input)
        for char in full:
            yield f"data: {json.dumps({'token': char})}\n\n"
            await asyncio.sleep(0.015)
        yield "data: [DONE]\n\n"

    def get_history(self, limit: int = 50) -> list[dict[str, str]]:
        return self.conv_memory.get_recent_messages(limit)

    async def new_session(self) -> None:
        self.conv_memory.clear()
        self.short_memory.clear()


app = FastAPI(title="Athena AI", docs_url=None, redoc_url=None)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: OrderedDict[str, WebAgent] = OrderedDict()
active_session_id: str = uuid.uuid4().hex


def get_session(sid: str | None = None) -> WebAgent:
    global active_session_id
    sid = sid or active_session_id
    if sid not in sessions:
        sessions[sid] = WebAgent(sid)
        if len(sessions) > 100:
            sessions.popitem(last=False)
    active_session_id = sid
    return sessions[sid]


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


class NewSessionRequest(BaseModel):
    session_id: str | None = None


@app.on_event("startup")
async def startup() -> None:
    agent = get_session()
    try:
        await agent.ensure_initialized()
        logger.info("Web server initialized with Ollama (%s)", settings.ollama_model)
    except Exception as e:
        logger.warning("Ollama not available at startup: %s", e)


@app.get("/api/health")
async def health() -> JSONResponse:
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            r = await client.get(f"{settings.ollama_host}/api/tags")
            if r.status_code == 200:
                models = [m["name"] for m in r.json().get("models", [])]
                model_ready = settings.ollama_model in models or not models
                return JSONResponse({
                    "status": "ok",
                    "ollama": True,
                    "models": models,
                    "active_model": settings.ollama_model,
                    "model_ready": model_ready,
                })
    except Exception:
        pass
    return JSONResponse({
        "status": "degraded",
        "ollama": False,
        "models": [],
        "active_model": settings.ollama_model,
        "model_ready": False,
    }, status_code=503)


@app.get("/api/model")
async def get_model() -> JSONResponse:
    return JSONResponse({"model": settings.ollama_model, "host": settings.ollama_host})


@app.post("/api/chat")
async def chat(req: ChatRequest) -> JSONResponse:
    agent = get_session(req.session_id)
    try:
        response = await agent.process(req.message)
        return JSONResponse({"response": response})
    except Exception as e:
        logger.exception("Chat error")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    agent = get_session(req.session_id)
    return StreamingResponse(
        agent.stream_response(req.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/session/new")
async def new_session(req: NewSessionRequest) -> JSONResponse:
    sid = req.session_id or uuid.uuid4().hex
    agent = WebAgent(sid)
    await agent.ensure_initialized()
    sessions[sid] = agent
    global active_session_id
    active_session_id = sid
    return JSONResponse({"session_id": sid})


@app.get("/api/sessions")
async def list_sessions() -> JSONResponse:
    result = []
    for sid in list(sessions.keys())[-50:]:
        agent = sessions.get(sid)
        if agent:
            msgs = agent.get_history(1)
            preview = msgs[0]["content"][:80] if msgs else "New chat"
            result.append({"id": sid[:12], "preview": preview, "created": sid[:8]})
    return JSONResponse({"sessions": result})


@app.get("/api/history")
async def get_history(session_id: str | None = None, limit: int = 50) -> JSONResponse:
    agent = get_session(session_id)
    msgs = agent.get_history(limit)
    return JSONResponse({"messages": msgs})


SYSTEM_CACHE: dict[str, Any] = {}
SYSTEM_CACHE_TIME = 0


def _get_sys_info() -> dict[str, Any]:
    import platform
    info: dict[str, Any] = {}

    uname = platform.uname()
    info["hostname"] = uname.node
    info["kernel"] = f"{uname.system} {uname.release} {uname.machine}"
    info["os"] = "Arch Linux"
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    info["os"] = line.split("=", 1)[1].strip().strip('"')
                    break
    except Exception:
        pass

    try:
        with open("/proc/uptime") as f:
            uptime_secs = float(f.read().split()[0])
        days, rem = divmod(uptime_secs, 86400)
        hours, rem = divmod(rem, 3600)
        mins = rem // 60
        info["uptime"] = f"{int(days)}d {int(hours)}h {int(mins)}m"
    except Exception:
        info["uptime"] = "N/A"

    try:
        with open("/proc/meminfo") as f:
            mem = {}
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    key = parts[0].strip()
                    val_str = parts[1].strip().split()[0]
                    try:
                        mem[key] = int(val_str) // 1024
                    except ValueError:
                        pass
        total = mem.get("MemTotal", 0)
        avail = mem.get("MemAvailable", 0)
        used = total - avail
        swap_total = mem.get("SwapTotal", 0)
        swap_free = mem.get("SwapFree", 0)
        info["ram"] = {
            "total_gb": round(total / 1024 / 1024, 1),
            "used_gb": round(used / 1024 / 1024, 1),
            "avail_gb": round(avail / 1024 / 1024, 1),
            "percent": round(used / total * 100, 1) if total else 0,
        }
        info["swap"] = {
            "total_gb": round(swap_total / 1024 / 1024, 1),
            "used_gb": round((swap_total - swap_free) / 1024 / 1024, 1),
        }
    except Exception:
        info["ram"] = {"total_gb": 0, "used_gb": 0, "avail_gb": 0, "percent": 0}
        info["swap"] = {"total_gb": 0, "used_gb": 0}

    try:
        with open("/proc/cpuinfo") as f:
            cpus = []
            current = {}
            for line in f:
                if line.strip() == "":
                    if current:
                        cpus.append(current)
                        current = {}
                    continue
                parts = line.split(":", 1)
                if len(parts) == 2:
                    current[parts[0].strip()] = parts[1].strip()
            if current:
                cpus.append(current)
        cores = len({c.get("physical id", "0") for c in cpus})
        threads = len(cpus)
        model = cpus[0].get("model name", "Unknown") if cpus else "Unknown"
        info["cpu"] = {
            "model": model,
            "cores": cores,
            "threads": threads,
            "arch": platform.machine(),
        }
        try:
            with open("/proc/loadavg") as f:
                loads = f.read().split()[:3]
                info["cpu"]["load"] = [float(x) for x in loads]
        except Exception:
            pass
    except Exception:
        info["cpu"] = {"model": "Unknown", "cores": 0, "threads": 0}

    try:
        import subprocess
        result = subprocess.run(
            ["lspci"], capture_output=True, text=True, timeout=5
        )
        gpu_lines = [l for l in result.stdout.split("\n") if "VGA" in l or "3D" in l or "Display" in l]
        info["gpu"] = [l.split(": ", 1)[1] if ": " in l else l for l in gpu_lines] if gpu_lines else ["Unknown"]
    except Exception:
        info["gpu"] = ["Unknown"]

    try:
        import subprocess
        result = subprocess.run(["df", "-h", "--total"], capture_output=True, text=True, timeout=5)
        lines = result.stdout.strip().split("\n")
        disks = []
        for line in lines[1:]:
            parts = line.split()
            if len(parts) >= 6:
                disks.append({
                    "filesystem": parts[0],
                    "size": parts[1],
                    "used": parts[2],
                    "avail": parts[3],
                    "use_percent": parts[4],
                    "mount": parts[5],
                })
        info["disks"] = disks
    except Exception:
        info["disks"] = []

    try:
        import subprocess
        result = subprocess.run(
            ["pacman", "-Q", "--color", "never"],
            capture_output=True, text=True, timeout=10,
        )
        info["packages"] = len(result.stdout.strip().split("\n"))
    except Exception:
        info["packages"] = 0

    try:
        import subprocess
        result = subprocess.run(
            ["ps", "-e", "--no-headers", "-o", "pid"],
            capture_output=True, text=True, timeout=5,
        )
        info["processes"] = len(result.stdout.strip().split("\n"))
    except Exception:
        info["processes"] = 0

    return info


def _get_sensors() -> list[dict[str, Any]]:
    sensors_list = []
    try:
        import subprocess
        result = subprocess.run(
            ["sensors", "-j"], capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            for chip, entries in data.items():
                for key, val in entries.items():
                    if isinstance(val, dict):
                        for subkey, subval in val.items():
                            if isinstance(subval, (int, float)):
                                sensors_list.append({
                                    "chip": chip,
                                    "label": f"{key} {subkey}",
                                    "value": round(float(subval), 1),
                                    "unit": "°C" if "temp" in subkey.lower() else "",
                                })
    except Exception:
        pass
    return sensors_list


@app.get("/api/system/info")
async def system_info() -> JSONResponse:
    global SYSTEM_CACHE, SYSTEM_CACHE_TIME
    now = time.time()
    if now - SYSTEM_CACHE_TIME < 5:
        return JSONResponse(SYSTEM_CACHE)
    info = _get_sys_info()
    info["sensors"] = _get_sensors()
    SYSTEM_CACHE = info
    SYSTEM_CACHE_TIME = now
    return JSONResponse(info)


@app.get("/api/system/sensors")
async def system_sensors() -> JSONResponse:
    sensors = _get_sensors()
    return JSONResponse({"sensors": sensors})


@app.websocket("/ws/terminal")
async def terminal_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    pid = -1
    master_fd = -1
    try:
        master_fd, slave_fd = pty.openpty()
        proc = await asyncio.create_subprocess_exec(
            "/bin/bash", "--login",
            stdin=slave_fd,
            stdout=slave_fd,
            stderr=slave_fd,
            preexec_fn=os.setsid,
        )
        pid = proc.pid
        os.close(slave_fd)

        loop = asyncio.get_running_loop()

        async def read_pty() -> None:
            nonlocal master_fd
            try:
                while True:
                    data = await loop.run_in_executor(None, os.read, master_fd, 4096)
                    if not data:
                        break
                    await websocket.send_bytes(data)
            except (BrokenPipeError, OSError, ConnectionError):
                pass
            except Exception:
                pass
            finally:
                try:
                    await websocket.close()
                except Exception:
                    pass

        async def write_pty() -> None:
            nonlocal master_fd
            try:
                while True:
                    data = await websocket.receive_bytes()
                    if data == b"\x03":
                        os.write(master_fd, data)
                        continue
                    try:
                        msg = json.loads(data.decode())
                        if msg.get("type") == "resize":
                            import termios
                            import struct
                            cols = msg.get("cols", 80)
                            rows = msg.get("rows", 24)
                            size = struct.pack("HHHH", rows, cols, 0, 0)
                            termios.tcsetwinsize(master_fd, (rows, cols))
                            fcntl.ioctl(master_fd, termios.TIOCSWINSZ, size)
                            continue
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        pass
                    os.write(master_fd, data)
            except WebSocketDisconnect:
                pass
            except Exception:
                pass
            finally:
                try:
                    os.write(master_fd, b"exit\n")
                except Exception:
                    pass

        await asyncio.gather(read_pty(), write_pty())
    except Exception as e:
        logger.error("Terminal error: %s", e)
    finally:
        if pid > 0:
            try:
                os.killpg(os.getpgid(pid), signal.SIGHUP)
            except Exception:
                try:
                    os.kill(pid, signal.SIGTERM)
                except Exception:
                    pass
        if master_fd > 0:
            try:
                os.close(master_fd)
            except Exception:
                pass


@app.get("/{path:path}")
async def serve_spa(path: str) -> FileResponse:
    filepath = os.path.join(STATIC_DIR, path)
    if os.path.isfile(filepath):
        return FileResponse(filepath)
    index = os.path.join(STATIC_DIR, "index.html")
    if os.path.isfile(index):
        return FileResponse(index)
    return JSONResponse({"error": "Not found"}, status_code=404)
