"""Load and save application settings and IR mappings."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from src.models import ButtonMapping, normalize_ir_code

ROOT = Path(__file__).resolve().parent.parent
APP_CONFIG_FILE = ROOT / "app_config.json"
IR_CONFIG_FILE = ROOT / "ir_config.json"

DEFAULT_APP = {
    "language": "tr",
    "last_port": "",
    "auto_connect": False,
    "start_with_windows": False,
    "baudrate": 9600,
}


class ConfigStore:
    def __init__(self) -> None:
        self.app: dict[str, Any] = dict(DEFAULT_APP)
        self.buttons: dict[str, ButtonMapping] = {}
        self.load()

    def load(self) -> None:
        self.app = dict(DEFAULT_APP)
        if APP_CONFIG_FILE.exists():
            try:
                loaded = json.loads(APP_CONFIG_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.app.update(loaded)
            except (OSError, json.JSONDecodeError):
                pass

        self.buttons = {}
        if IR_CONFIG_FILE.exists():
            try:
                data = json.loads(IR_CONFIG_FILE.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                data = {}
            if isinstance(data, dict):
                for ir_code, payload in data.items():
                    if isinstance(payload, dict):
                        button = ButtonMapping.from_dict(ir_code, payload)
                        self.buttons[button.ir_code] = button

    def save_app(self) -> None:
        APP_CONFIG_FILE.write_text(
            json.dumps(self.app, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def save_buttons(self) -> None:
        payload = {code: button.to_dict() for code, button in self.buttons.items()}
        IR_CONFIG_FILE.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def language(self) -> str:
        return self.app.get("language") or "tr"

    def set_language(self, language: str) -> None:
        self.app["language"] = language
        self.save_app()

    def set_last_port(self, port: str) -> None:
        self.app["last_port"] = port
        self.save_app()

    def update_settings(self, patch: dict[str, Any]) -> dict[str, Any]:
        for key in ("language", "last_port", "auto_connect", "start_with_windows", "baudrate"):
            if key in patch:
                self.app[key] = patch[key]
        self.save_app()
        return self.app

    def list_buttons(self) -> list[ButtonMapping]:
        return sorted(self.buttons.values(), key=lambda item: item.name.lower())

    def get_button(self, ir_code: str) -> Optional[ButtonMapping]:
        code = normalize_ir_code(ir_code)
        direct = self.buttons.get(code)
        if direct:
            return direct
        for button in self.buttons.values():
            if button.matches_code(code):
                return button
        return None

    def upsert_button(self, button: ButtonMapping) -> ButtonMapping:
        if not button.ir_code:
            raise ValueError("IR code is required")
        self.buttons[button.ir_code] = button
        self.save_buttons()
        return button

    def remove_button(self, ir_code: str) -> bool:
        button = self.get_button(ir_code)
        if not button:
            return False
        del self.buttons[button.ir_code]
        self.save_buttons()
        return True
