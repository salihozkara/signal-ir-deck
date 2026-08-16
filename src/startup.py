"""Windows startup shortcut for SIGNAL."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from src.config import ROOT

SHORTCUT_NAME = "SIGNAL IR Control Deck.lnk"


def _ps_lit(value: object) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def startup_dir() -> Path:
    appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def shortcut_path() -> Path:
    return startup_dir() / SHORTCUT_NAME


def is_enabled() -> bool:
    return shortcut_path().exists()


def _pythonw() -> Path:
    exe = Path(sys.executable)
    if exe.name.lower() == "python.exe":
        candidate = exe.with_name("pythonw.exe")
        if candidate.exists():
            return candidate
    return exe


def enable() -> None:
    folder = startup_dir()
    folder.mkdir(parents=True, exist_ok=True)
    target = _pythonw()
    script = ROOT / "run.py"
    path = shortcut_path()
    command = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut({_ps_lit(path)}); "
        f"$s.TargetPath = {_ps_lit(target)}; "
        f"$s.Arguments = {_ps_lit(script)}; "
        f"$s.WorkingDirectory = {_ps_lit(ROOT)}; "
        "$s.WindowStyle = 1; "
        "$s.Description = 'SIGNAL IR Control Deck'; "
        "$s.Save()"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if result.returncode != 0 or not path.exists():
        raise RuntimeError((result.stderr or result.stdout or "Failed to create startup shortcut").strip())


def disable() -> None:
    path = shortcut_path()
    if path.exists():
        path.unlink()


def set_enabled(enabled: bool) -> bool:
    if enabled:
        enable()
    else:
        disable()
    return is_enabled()
