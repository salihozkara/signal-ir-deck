"""Launch SIGNAL, the IR remote control deck."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path


def _stdio_usable(stream) -> bool:
    if stream is None:
        return False
    try:
        stream.write("")
        return True
    except Exception:
        return False


def attach_stdio() -> None:
    if _stdio_usable(sys.stdout) and _stdio_usable(sys.stderr):
        return
    folder = Path(os.environ.get("LOCALAPPDATA") or ".") / "SIGNAL"
    folder.mkdir(parents=True, exist_ok=True)
    stream = (folder / "runtime.log").open("a", encoding="utf-8")
    sys.stdout = sys.stderr = stream


attach_stdio()

if "--startup" in sys.argv:
    time.sleep(8)

from src.__main__ import main

if __name__ == "__main__":
    main()
