"""System tray icon for SIGNAL."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
import webbrowser
from typing import Any, Optional

from src import startup

from PIL import Image, ImageDraw

HOST = "127.0.0.1"
PORT = 8765
URL = f"http://{HOST}:{PORT}/"


def _request(path: str, method: str = "GET", payload: Optional[dict] = None) -> dict[str, Any]:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        f"{URL}{path.lstrip('/')}",
        data=data,
        headers=headers,
        method=method,
    )
    with urllib.request.urlopen(request, timeout=4) as response:
        return json.loads(response.read().decode("utf-8"))


def _state() -> dict[str, Any]:
    try:
        return _request("/api/state")
    except Exception:
        return {}


def _language() -> str:
    return ((_state().get("settings") or {}).get("language")) or "tr"


def _tr() -> bool:
    return _language() != "en"


def make_icon() -> Image.Image:
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((2, 2, 61, 61), radius=16, fill=(10, 9, 8, 255))
    draw.ellipse((18, 18, 46, 46), fill=(255, 106, 26, 255))
    draw.ellipse((26, 24, 34, 32), fill=(255, 209, 154, 220))
    return image


def open_ui(icon=None, item=None) -> None:
    webbrowser.open(URL)


def _connected() -> bool:
    return bool(_state().get("connected"))


def _toggle_connection(icon=None, item=None) -> None:
    state = _state()
    try:
        if state.get("connected"):
            _request("/api/disconnect", method="POST", payload={})
            return
        port = state.get("port") or (state.get("settings") or {}).get("last_port")
        if not port:
            ports = state.get("ports") or []
            port = ports[0]["device"] if ports else ""
        if not port:
            return
        _request("/api/connect", method="POST", payload={"port": port})
    except urllib.error.HTTPError:
        pass


def _toggle_startup(icon=None, item=None) -> None:
    enabled = not startup.is_enabled()
    try:
        _request(
            "/api/settings",
            method="POST",
            payload={"start_with_windows": enabled},
        )
    except Exception:
        if enabled:
            startup.enable()
        else:
            startup.disable()


def run_tray(on_quit) -> None:
    import pystray
    from pystray import MenuItem as Item

    def quit_app(icon, item) -> None:
        icon.stop()
        on_quit()

    menu = pystray.Menu(
        Item(lambda item: "SIGNAL'i aç" if _tr() else "Open SIGNAL", open_ui, default=True),
        Item(
            lambda item: (
                ("Bağlantıyı kes" if _connected() else "Arduino bağla")
                if _tr()
                else ("Disconnect" if _connected() else "Connect Arduino")
            ),
            _toggle_connection,
        ),
        Item(
            lambda item: "Cihaz ile başlat" if _tr() else "Start with Windows",
            _toggle_startup,
            checked=lambda item: startup.is_enabled(),
        ),
        pystray.Menu.SEPARATOR,
        Item(lambda item: "Çıkış" if _tr() else "Quit", quit_app),
    )
    icon = pystray.Icon("signal", make_icon(), "SIGNAL", menu)
    icon.run()
