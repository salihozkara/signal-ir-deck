"""Data models for IR button mappings and settings."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


REPEATABLE_TASKS = {
    "volume_up",
    "volume_down",
    "nexttrack",
    "prevtrack",
    "up",
    "down",
    "left",
    "right",
    "pageup",
    "pagedown",
    "w",
    "a",
    "s",
    "d",
    "brightness_up",
    "brightness_down",
}

NON_KEY_TASKS = {
    "volume_up",
    "volume_down",
    "mute",
    "cycle_output",
    "cycle_input",
    "mute_mic",
    "sound_settings",
    "monitor_off",
    "brightness_up",
    "brightness_down",
    "shutdown",
    "sleep",
    "lock",
}

KEY_MODES = ("tap", "repeat", "hold")


@dataclass
class Action:
    type: str
    task: Optional[str] = None
    keys: list[str] = field(default_factory=list)
    path: Optional[str] = None
    args: list[str] = field(default_factory=list)
    admin: bool = False
    code: Optional[str] = None
    kind: Optional[str] = None
    device_id: Optional[str] = None
    key_mode: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"type": self.type}
        if self.type == "task":
            data["task"] = self.task
        elif self.type == "keys":
            data["keys"] = self.keys
        elif self.type == "app":
            data["path"] = self.path
            data["args"] = self.args
            data["admin"] = self.admin
        elif self.type == "script":
            data["code"] = self.code or ""
        elif self.type == "device":
            data["kind"] = self.kind or "output"
            data["device_id"] = self.device_id or ""
        if self.key_mode in KEY_MODES:
            data["key_mode"] = self.key_mode
        return data

    @classmethod
    def from_dict(cls, data: Optional[dict[str, Any]]) -> Optional["Action"]:
        if not data:
            return None
        action_type = data.get("type") or data.get("action_type") or "task"
        if action_type == "keyboard":
            action_type = "keys"
        if action_type == "custom_key":
            action_type = "keys"
            key_name = (data.get("custom_key_action") or {}).get("key_name")
            keys = [key_name.lower()] if key_name else []
            return cls(type="keys", keys=keys)

        task = data.get("task") or data.get("task_type")
        keys = list(data.get("keys") or [])
        keyboard = data.get("keyboard_action") or {}
        if not keys and keyboard.get("keys"):
            keys = list(keyboard["keys"])

        app = data.get("app_action") or {}
        path = data.get("path") or app.get("app_path")
        args = data.get("args")
        if args is None:
            args = app.get("arguments") or []
        if isinstance(args, str):
            args = [args] if args else []
        admin = bool(data.get("admin") or app.get("run_as_admin"))

        script = data.get("script_action") or {}
        code = data.get("code")
        if code is None:
            code = script.get("script_code")

        mode = str(data.get("key_mode") or "").strip().lower()
        return cls(
            type=action_type,
            task=task,
            keys=keys,
            path=path,
            args=list(args),
            admin=admin,
            code=code,
            kind=data.get("kind"),
            device_id=data.get("device_id") or "",
            key_mode=mode if mode in KEY_MODES else None,
        )

    def label(self) -> str:
        if self.type == "task":
            return self.task or "task"
        if self.type == "keys":
            return "+".join(self.keys) if self.keys else "keys"
        if self.type == "app":
            if not self.path:
                return "app"
            return self.path.replace("/", "\\").split("\\")[-1]
        if self.type == "script":
            return "script"
        if self.type == "device":
            kind = self.kind or "output"
            if not self.device_id:
                return f"next {kind}"
            return f"{kind}:{self.device_id[-8:]}"
        return self.type

    def looks_like_key(self) -> bool:
        if self.type == "keys":
            return bool(self.keys)
        if self.type != "task":
            return False
        task = self.task or ""
        if not task or task.startswith("open:") or task in NON_KEY_TASKS:
            return False
        return True

    def _legacy_repeatable(self) -> bool:
        if self.type == "task":
            return (self.task or "") in REPEATABLE_TASKS
        if self.type == "keys" and len(self.keys) == 1:
            return self.keys[0] in REPEATABLE_TASKS
        return False

    def effective_key_mode(self, event: str = "press") -> str:
        if self.key_mode in KEY_MODES:
            return self.key_mode
        if self._legacy_repeatable():
            return "repeat"
        if event == "hold" and self.looks_like_key():
            return "repeat"
        return "tap"

    def is_repeatable(self) -> bool:
        if self.key_mode == "repeat":
            return True
        if self.key_mode in ("tap", "hold"):
            return False
        return self._legacy_repeatable()


@dataclass
class IrBinding:
    code: str
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"code": self.code}
        if self.note:
            data["note"] = self.note
        return data


@dataclass
class ButtonMapping:
    bindings: list[IrBinding] = field(default_factory=list)
    name: str = "Unnamed"
    enabled: bool = True
    description: str = ""
    on_press: list[Action] = field(default_factory=list)
    on_hold: list[Action] = field(default_factory=list)
    on_release: list[Action] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.bindings = parse_ir_bindings(self.bindings)

    @property
    def ir_codes(self) -> list[str]:
        return [item.code for item in self.bindings]

    @property
    def ir_code(self) -> str:
        return self.bindings[0].code if self.bindings else ""

    def matches_code(self, code: str) -> bool:
        return normalize_ir_code(code) in self.ir_codes

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "ir_code": self.ir_code,
            "ir_codes": [item.to_dict() for item in self.bindings],
            "name": self.name,
            "enabled": self.enabled,
            "description": self.description or None,
        }
        if self.on_press:
            data["on_press"] = [action.to_dict() for action in self.on_press]
        if self.on_hold:
            data["on_hold"] = [action.to_dict() for action in self.on_hold]
        if self.on_release:
            data["on_release"] = [action.to_dict() for action in self.on_release]
        return data

    @classmethod
    def from_dict(cls, ir_code: str, data: dict[str, Any]) -> "ButtonMapping":
        if "on_press" in data or "ir_code" in data or "ir_codes" in data:
            return cls(
                bindings=parse_ir_bindings(data.get("ir_codes"), data.get("ir_code"), ir_code),
                name=data.get("name") or "Unnamed",
                enabled=data.get("enabled", True),
                description=data.get("description") or "",
                on_press=parse_actions(data.get("on_press")),
                on_hold=parse_actions(data.get("on_hold")),
                on_release=parse_actions(data.get("on_release")),
            )

        task = data.get("task") or ""
        action = _legacy_task_to_action(task)
        return cls(
            bindings=parse_ir_bindings(ir_code),
            name=data.get("name") or "Unnamed",
            enabled=True,
            on_press=[action] if action else [],
        )

    def actions_for(self, event: str) -> list[Action]:
        if event == "press":
            actions = list(self.on_press)
            seen = {(item.type, item.task, tuple(item.keys), item.key_mode) for item in actions}
            for action in self.on_hold:
                if action.effective_key_mode("hold") != "hold":
                    continue
                fingerprint = (action.type, action.task, tuple(action.keys), action.key_mode)
                if fingerprint in seen:
                    continue
                actions.append(action)
            return actions
        if event == "hold":
            if self.on_hold:
                return list(self.on_hold)
            return [action for action in self.on_press if action.is_repeatable()]
        if event == "release":
            return list(self.on_release)
        return []

    def summary(self) -> str:
        parts: list[str] = []
        if self.on_press:
            parts.append(" + ".join(action.label() for action in self.on_press))
        if self.on_hold:
            parts.append("hold:" + " + ".join(action.label() for action in self.on_hold))
        if self.on_release:
            parts.append("up:" + " + ".join(action.label() for action in self.on_release))
        return " · ".join(parts) if parts else "—"


def parse_ir_bindings(*groups: Any) -> list[IrBinding]:
    bindings: list[IrBinding] = []
    seen: set[str] = set()
    for group in groups:
        if group is None:
            continue
        values = group if isinstance(group, list) else [group]
        for value in values:
            code = ""
            note = ""
            if isinstance(value, IrBinding):
                code, note = value.code, value.note
            elif isinstance(value, str):
                code = value
            elif isinstance(value, dict):
                code = value.get("code") or value.get("ir_code") or ""
                note = value.get("note") or value.get("label") or ""
            code = normalize_ir_code(str(code) if code is not None else "")
            if not code or code in seen:
                continue
            seen.add(code)
            bindings.append(IrBinding(code=code, note=str(note or "").strip()))
    return bindings


def parse_actions(data: Any) -> list[Action]:
    if not data:
        return []
    if isinstance(data, list):
        actions = [Action.from_dict(item) for item in data if isinstance(item, dict)]
        return [action for action in actions if action and action.type != "none"]
    if isinstance(data, dict):
        action = Action.from_dict(data)
        return [action] if action and action.type != "none" else []
    return []


def normalize_ir_code(value: str) -> str:
    code = (value or "").strip().upper()
    if code.startswith("0X"):
        code = code[2:]
    return code


def _legacy_task_to_action(task: str) -> Optional[Action]:
    if not task:
        return None
    if task.startswith("open:"):
        return Action(type="app", path=task[5:])
    if "+" in task:
        return Action(type="keys", keys=[part.strip().lower() for part in task.split("+") if part.strip()])
    return Action(type="task", task=task)
