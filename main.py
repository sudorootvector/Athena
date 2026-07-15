#!/usr/bin/env python3

from __future__ import annotations

import asyncio
import signal
import sys

from jarvis.ui.terminal import TerminalUI
from jarvis.utils.logger import setup_logger


def handle_signal(sig: int, frame: object) -> None:
    raise KeyboardInterrupt()


async def main() -> None:
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    ui = TerminalUI()

    try:
        await ui.initialize()
        await ui.run()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
    finally:
        await ui.cleanup()


def entry() -> None:
    setup_logger(
        name="jarvis",
        level="INFO",
    )
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    entry()
