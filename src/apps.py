"""Launch Windows applications by path or known name."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

KNOWN_APPS = {
    "notepad": "notepad.exe",
    "calc": "calc.exe",
    "calculator": "calc.exe",
    "mspaint": "mspaint.exe",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "explorer": "explorer.exe",
    "write": "write.exe",
    "powershell": "powershell.exe",
}

BROWSER_CANDIDATES = {
    "chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
    "msedge": [
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ],
    "firefox": [
        r"C:\Program Files\Mozilla Firefox\firefox.exe",
        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
    ],
}


def resolve_app(path: str) -> str:
    raw = (path or "").strip().strip('"')
    if not raw:
        raise FileNotFoundError("Application path is empty")

    lowered = raw.lower()
    if lowered in KNOWN_APPS:
        found = shutil.which(KNOWN_APPS[lowered])
        if found:
            return found
        return KNOWN_APPS[lowered]

    stem = Path(raw).stem.lower()
    if stem in BROWSER_CANDIDATES:
        for candidate in BROWSER_CANDIDATES[stem]:
            if os.path.exists(candidate):
                return candidate
        which = shutil.which(stem)
        if which:
            return which

    if os.path.exists(raw):
        return raw

    which = shutil.which(raw)
    if which:
        return which

    return raw


def launch(path: str, args: list[str] | None = None, admin: bool = False) -> bool:
    resolved = resolve_app(path)
    arguments = [item for item in (args or []) if item]
    if admin:
        params = subprocess.list2cmdline(arguments) if arguments else ""
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", f"Start-Process -FilePath {resolved!r} -Verb RunAs" + (f" -ArgumentList {params!r}" if params else "")],
            check=False,
        )
        return True

    command = [resolved, *arguments]
    subprocess.Popen(command, shell=False)
    return True


def common_apps() -> list[dict[str, str]]:
    items = [
        {"name": "Notepad", "path": "notepad.exe"},
        {"name": "Calculator", "path": "calc.exe"},
        {"name": "Paint", "path": "mspaint.exe"},
        {"name": "Command Prompt", "path": "cmd.exe"},
        {"name": "PowerShell", "path": "powershell.exe"},
        {"name": "File Explorer", "path": "explorer.exe"},
        {"name": "Task Manager", "path": "taskmgr.exe"},
    ]
    for name, candidates in (
        ("Google Chrome", BROWSER_CANDIDATES["chrome"]),
        ("Microsoft Edge", BROWSER_CANDIDATES["msedge"]),
        ("Mozilla Firefox", BROWSER_CANDIDATES["firefox"]),
    ):
        for candidate in candidates:
            if os.path.exists(candidate):
                items.append({"name": name, "path": candidate})
                break
    return items
