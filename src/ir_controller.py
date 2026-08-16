"""Arduino serial listener for IR codes."""

from __future__ import annotations

import threading
import time
from typing import Callable, Optional

import serial
import serial.tools.list_ports

from src.models import normalize_ir_code

LogFn = Callable[[str, str], None]
EventFn = Callable[[str, str], None]


def _port_priority(item: dict[str, str]) -> tuple[int, str]:
    blob = f"{item.get('description', '')} {item.get('hwid', '')}".lower()
    device = (item.get("device") or "").upper()
    if any(token in blob for token in ("ch340", "ch341", "arduino", "usb-serial", "usb serial", "cp210", "ftdi")):
        return (0, device)
    if "usb" in blob:
        return (1, device)
    if device == "COM1":
        return (9, device)
    return (5, device)


class IRController:
    def __init__(self, on_event: EventFn, log: Optional[LogFn] = None) -> None:
        self._on_event = on_event
        self._log = log or (lambda *_args: None)
        self._serial: Optional[serial.Serial] = None
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self.port: Optional[str] = None
        self.learning = False
        self.last_code: Optional[str] = None
        self._last_seen: dict[str, float] = {}
        self._debounce = 0.18

    @staticmethod
    def list_ports() -> list[dict[str, str]]:
        ports = []
        for item in serial.tools.list_ports.comports():
            ports.append(
                {
                    "device": item.device,
                    "description": item.description or item.device,
                    "hwid": item.hwid or "",
                }
            )
        ports.sort(key=_port_priority)
        return ports

    @property
    def connected(self) -> bool:
        return bool(self._serial and self._serial.is_open and self._running)

    def connect(self, port: str, baudrate: int = 9600) -> bool:
        self.disconnect()
        try:
            self._serial = serial.Serial(port, baudrate, timeout=0.2)
            time.sleep(1.6)
            self._running = True
            self.port = port
            self._thread = threading.Thread(target=self._listen, daemon=True)
            self._thread.start()
            self._log(f"Connected to {port}", "ok")
            return True
        except Exception as exc:
            self._serial = None
            self._running = False
            self.port = None
            self._log(f"Connection failed: {exc}", "error")
            return False

    def disconnect(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1)
        self._thread = None
        if self._serial:
            try:
                if self._serial.is_open:
                    self._serial.close()
            except Exception:
                pass
        if self.port:
            self._log("Disconnected", "info")
        self._serial = None
        self.port = None

    def start_learning(self) -> None:
        self.learning = True
        self._log("Learning mode — press a remote button", "info")

    def stop_learning(self) -> None:
        if self.learning:
            self.learning = False
            self._log("Learning mode off", "info")

    def _listen(self) -> None:
        while self._running and self._serial and self._serial.is_open:
            try:
                line = self._serial.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                self._handle_line(line)
            except Exception as exc:
                if self._running:
                    self._log(f"Serial error: {exc}", "error")
                break

    def _handle_line(self, line: str) -> None:
        if line.startswith("IR:REPEAT:"):
            code = normalize_ir_code(line[10:])
            self._emit("hold", code)
            return
        if line.startswith("IR:RELEASE:"):
            code = normalize_ir_code(line[11:])
            self._log(f"Released {code}", "info")
            self._emit("release", code)
            return
        if line.startswith("IR:"):
            code = normalize_ir_code(line[3:])
            now = time.time()
            last = self._last_seen.get(code, 0)
            if now - last < self._debounce and not self.learning:
                return
            self._last_seen[code] = now
            self.last_code = code
            self._log(f"IR {code}", "ir")
            if self.learning:
                self.learning = False
                self._emit("learn", code)
                self._log(f"Captured {code}", "ok")
                return
            self._emit("press", code)
            return
        if line:
            self._log(f"Arduino: {line}", "info")

    def _emit(self, event: str, code: str) -> None:
        if not code:
            return
        self._on_event(event, code)
