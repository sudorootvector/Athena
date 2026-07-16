#!/usr/bin/env python3
"""Athena AI — Web UI (localhost)"""

import uvicorn
from jarvis.config import settings

if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000
    print(f"  ╔══════════════════════════════════════╗")
    print(f"  ║        Athena AI Control System       ║")
    print(f"  ║                                      ║")
    print(f"  ║  → http://{host}:{port}                ║")
    print(f"  ║  → Model: {settings.ollama_model}                  ║")
    print(f"  ║  → Host:  {settings.ollama_host}          ║")
    print(f"  ║                                      ║")
    print(f"  ║  Press Ctrl+C to stop                ║")
    print(f"  ╚══════════════════════════════════════╝")
    uvicorn.run(
        "jarvis.web.server:app",
        host=host,
        port=port,
        log_level="info",
        reload=False,
    )
