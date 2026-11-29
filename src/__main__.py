"""Launch SIGNAL, the IR remote control deck."""

from __future__ import annotations

import argparse
import ctypes
import threading
import time
import webbrowser
from typing import Optional

from src.server import app, store
from src import startup

HOST = "127.0.0.1"
PORT = 8765
URL = f"http://{HOST}:{PORT}/"
MUTEX_NAME = "Local\\SIGNAL_IR_Control_Deck"
ERROR_ALREADY_EXISTS = 183

_server = None
_mutex = None


def wait_for_server(timeout: float = 8.0) -> bool:
    import urllib.request

    deadline = time.time() + timeout
    endpoint = f"{URL}api/state"
    while time.time() < deadline:
        try:
            urllib.request.urlopen(endpoint, timeout=0.4)
            return True
        except Exception:
            time.sleep(0.15)
    return False


def server_already_running() -> bool:
    return wait_for_server(timeout=0.6)


def run_server() -> None:
    global _server
    import uvicorn

    config = uvicorn.Config(app, host=HOST, port=PORT, log_level="warning")
    _server = uvicorn.Server(config)
    _server.install_signal_handlers = lambda: None
    _server.run()


def stop_server() -> None:
    if _server is not None:
        _server.should_exit = True


def acquire_mutex() -> bool:
    global _mutex
    _mutex = ctypes.windll.kernel32.CreateMutexW(None, False, MUTEX_NAME)
    return ctypes.windll.kernel32.GetLastError() != ERROR_ALREADY_EXISTS


def _refresh_startup() -> None:
    if not (store.app.get("start_with_windows") or startup.is_enabled()):
        return
    try:
        startup.enable()
    except Exception as exc:
        print(f"Startup registration failed: {exc}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="SIGNAL IR Control Deck")
    parser.add_argument("--browser", action="store_true", help="Open the web UI once")
    parser.add_argument("--window", action="store_true", help="Open a desktop window")
    parser.add_argument("--no-tray", action="store_true", help="Run server without a tray icon")
    parser.add_argument("--no-window", action="store_true", help="Alias for --no-tray")
    parser.add_argument("--startup", action="store_true", help="Launched at Windows logon")
    args = parser.parse_args()
    no_tray = args.no_tray or args.no_window

    already = server_already_running()
    thread: Optional[threading.Thread] = None
    if not already:
        thread = threading.Thread(target=run_server, daemon=False)
        thread.start()
        timeout = 20.0 if args.startup else 8.0
        if not wait_for_server(timeout=timeout):
            print("Server failed to start. Try: python run.py --no-tray", flush=True)
            return

    if args.window:
        try:
            import webview

            webview.create_window(
                "SIGNAL — IR Control Deck",
                URL,
                width=1360,
                height=860,
                min_size=(980, 680),
                background_color="#0a0908",
            )
            webview.start()
        except Exception:
            webbrowser.open(URL)
            if thread:
                thread.join()
        return

    if args.browser:
        webbrowser.open(URL)

    if no_tray:
        if thread:
            thread.join()
        return

    if not acquire_mutex():
        if not args.startup:
            webbrowser.open(URL)
        return

    _refresh_startup()
    print(f"SIGNAL running at {URL}", flush=True)
    from src.tray import run_tray

    last_error = None
    for attempt in range(8 if args.startup else 3):
        try:
            run_tray(on_quit=stop_server)
            return
        except Exception as exc:
            last_error = exc
            print(f"Tray start failed ({attempt + 1}): {exc}", flush=True)
            time.sleep(2)

    print(f"Running without tray: {last_error}", flush=True)
    if thread:
        thread.join()


if __name__ == "__main__":
    main()
