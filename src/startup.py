"""Windows startup registration for SIGNAL."""

from __future__ import annotations

import os
import subprocess
import sys
import winreg
from pathlib import Path

from src.config import ROOT

SHORTCUT_NAME = "SIGNAL IR Control Deck.lnk"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = "SIGNAL"


def _ps_lit(value: object) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def startup_dir() -> Path:
    appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def shortcut_path() -> Path:
    return startup_dir() / SHORTCUT_NAME


def _pythonw() -> Path:
    exe = Path(getattr(sys, "_base_executable", None) or sys.executable)
    if exe.name.lower() in {"python.exe", "pythonw.exe"}:
        candidate = exe.with_name("pythonw.exe")
        if candidate.exists():
            return candidate
    return exe


def _command() -> str:
    return f'{_pythonw()} "{ROOT / "run.py"}" --startup'


def is_enabled() -> bool:
    if shortcut_path().exists():
        return True
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, RUN_VALUE)
        return True
    except OSError:
        return False


def enable() -> None:
    folder = startup_dir()
    folder.mkdir(parents=True, exist_ok=True)
    target = _pythonw()
    script = ROOT / "run.py"
    path = shortcut_path()
    arguments = f'"{script}" --startup'
    command = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut({_ps_lit(path)}); "
        f"$s.TargetPath = {_ps_lit(target)}; "
        f"$s.Arguments = {_ps_lit(arguments)}; "
        f"$s.WorkingDirectory = {_ps_lit(ROOT)}; "
        "$s.WindowStyle = 7; "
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

    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, RUN_VALUE, 0, winreg.REG_SZ, _command())


def disable() -> None:
    path = shortcut_path()
    if path.exists():
        path.unlink()
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, RUN_VALUE)
    except FileNotFoundError:
        pass
    except OSError:
        pass


def set_enabled(enabled: bool) -> bool:
    if enabled:
        enable()
    else:
        disable()
    return is_enabled()
