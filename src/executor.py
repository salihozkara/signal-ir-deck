"""Execute mapped IR actions."""

from __future__ import annotations

import subprocess
from typing import Callable, Optional

from src import apps, audio, keyboard
from src.audio import AudioRouter, VolumeControl
from src.models import Action, normalize_ir_code
from src.scripts import execute_script

LogFn = Callable[[str, str], None]


class TaskExecutor:
    def __init__(self, log: Optional[LogFn] = None) -> None:
        self._log = log or (lambda *_args: None)
        self.volume = VolumeControl()
        self.router = AudioRouter()
        self._held: dict[str, list[int]] = {}
        self._tapped_once: dict[str, set[tuple]] = {}

    def log(self, message: str, level: str = "info") -> None:
        self._log(message, level)

    def execute_many(
        self,
        actions: Optional[list[Action]],
        event: str = "press",
        confirm_shutdown: bool = False,
        ir_code: str = "",
        test: bool = False,
    ) -> dict:
        if not actions:
            return {"ok": False, "error": "No action"}
        if event == "press" and not test:
            self.release_held(ir_code)
        combined = {"ok": True}
        for action in actions:
            result = self.execute(
                action,
                event=event,
                confirm_shutdown=confirm_shutdown,
                ir_code=ir_code,
                test=test,
            )
            if result.get("needs_confirm"):
                return result
            if result.get("volume"):
                combined["volume"] = result["volume"]
            if result.get("audio"):
                combined["audio"] = result["audio"]
            if result.get("skipped"):
                continue
            if not result.get("ok"):
                combined["ok"] = False
                combined["error"] = result.get("error")
        return combined

    def execute(
        self,
        action: Optional[Action],
        event: str = "press",
        confirm_shutdown: bool = False,
        ir_code: str = "",
        test: bool = False,
    ) -> dict:
        if not action:
            return {"ok": False, "error": "No action"}

        try:
            key_names = _key_names(action)
            if key_names:
                return self._execute_key_action(action, key_names, event, ir_code, test)
            if action.type == "task":
                return self._execute_task(action.task or "", event, confirm_shutdown)
            if action.type == "app":
                if event != "press":
                    return {"ok": True, "skipped": True}
                apps.launch(action.path or "", action.args, action.admin)
                self.log(f"Launched {action.path}")
                return {"ok": True}
            if action.type == "script":
                ok, output = execute_script(action.code or "")
                if output:
                    self.log(output, "info" if ok else "error")
                return {"ok": ok, "output": output}
            if action.type == "device":
                return self._execute_device(action)
            return {"ok": False, "error": f"Unknown action type: {action.type}"}
        except Exception as exc:
            self.log(str(exc), "error")
            return {"ok": False, "error": str(exc)}

    def release_held(self, ir_code: str) -> None:
        code = normalize_ir_code(ir_code)
        self._tapped_once.pop(code, None)
        vks = self._held.pop(code, None)
        if not vks:
            return
        keyboard.release_keys(vks)
        self.log("Keys released")

    def release_all(self) -> None:
        for code in list(self._held):
            self.release_held(code)
        self._tapped_once.clear()

    def _execute_key_action(
        self,
        action: Action,
        names: list[str],
        event: str,
        ir_code: str,
        test: bool,
    ) -> dict:
        mode = action.effective_key_mode(event)
        label = "+".join(names)

        if test or mode != "hold":
            if mode == "tap" and event == "hold":
                fingerprint = (action.type, action.task or "", tuple(names))
                fired = self._tapped_once.setdefault(normalize_ir_code(ir_code), set())
                if fingerprint in fired:
                    return {"ok": True, "skipped": True}
                fired.add(fingerprint)
            keyboard.press_combination(names)
            self.log(f"Keys: {label}" if action.type == "keys" else f"Key: {label}")
            return {"ok": True}

        if event == "release":
            return {"ok": True, "skipped": True}

        codes = keyboard.names_to_vks(names)
        if not codes:
            return {"ok": False, "error": f"Unknown keys: {label}"}
        held = self._held.setdefault(normalize_ir_code(ir_code), [])
        if codes and all(vk in held for vk in codes):
            return {"ok": True, "skipped": True}
        keyboard.press_keys_down(codes)
        held.extend(vk for vk in codes if vk not in held)
        self.log(f"Hold {label}")
        return {"ok": True}

    def _execute_device(self, action: Action) -> dict:
        kind = action.kind if action.kind in ("output", "input") else "output"
        if action.device_id:
            current = self.router.set_default(action.device_id, kind)
        else:
            current = self.router.cycle(kind)
        label = "Hoparlör" if kind == "output" else "Mikrofon"
        self.log(f"{label}: {current.get('name')}")
        self.volume._endpoint = None
        return {"ok": True, "audio": self.router.snapshot(), "volume": self.volume.get()}

    def _execute_task(self, task: str, event: str, confirm_shutdown: bool) -> dict:
        if task == "volume_up":
            state = self.volume.change(0.02)
            self.log(f"Volume {int((state.get('level') or 0) * 100)}%")
            return {"ok": True, "volume": state}
        if task == "volume_down":
            state = self.volume.change(-0.02)
            self.log(f"Volume {int((state.get('level') or 0) * 100)}%")
            return {"ok": True, "volume": state}
        if task == "mute":
            state = self.volume.toggle_mute()
            self.log("Muted" if state.get("muted") else "Unmuted")
            return {"ok": True, "volume": state}
        if task == "cycle_output":
            current = self.router.cycle("output")
            self.log(f"Output: {current.get('name')}")
            self.volume._endpoint = None
            return {"ok": True, "audio": self.router.snapshot(), "volume": self.volume.get()}
        if task == "cycle_input":
            current = self.router.cycle("input")
            self.log(f"Mic: {current.get('name')}")
            return {"ok": True, "audio": self.router.snapshot()}
        if task == "mute_mic":
            state = self.router.toggle_mic_mute()
            self.log("Microphone muted" if state.get("muted") else "Microphone on")
            return {"ok": True, "audio": self.router.snapshot()}
        if task == "sound_settings":
            audio.open_sound_settings()
            self.log("Opened sound settings")
            return {"ok": True}
        if task == "monitor_off":
            audio.monitor_off()
            self.log("Display off")
            return {"ok": True}
        if task == "brightness_up":
            level = audio.change_brightness(10)
            self.log(f"Brightness {level}%")
            return {"ok": True, "brightness": level}
        if task == "brightness_down":
            level = audio.change_brightness(-10)
            self.log(f"Brightness {level}%")
            return {"ok": True, "brightness": level}

        if task == "shutdown":
            if event != "press":
                return {"ok": True, "skipped": True}
            if not confirm_shutdown:
                return {"ok": False, "needs_confirm": True, "error": "shutdown_confirm"}
            subprocess.run(["shutdown", "/s", "/t", "5"], check=False)
            self.log("Shutdown scheduled in 5 seconds", "warn")
            return {"ok": True}
        if task == "sleep":
            if event != "press":
                return {"ok": True, "skipped": True}
            subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], check=False)
            return {"ok": True}
        if task == "lock":
            if event != "press":
                return {"ok": True, "skipped": True}
            subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=False)
            return {"ok": True}

        if task.startswith("open:"):
            if event != "press":
                return {"ok": True, "skipped": True}
            apps.launch(task[5:])
            self.log(f"Launched {task[5:]}")
            return {"ok": True}

        self.log(f"Unknown task: {task}", "error")
        return {"ok": False, "error": f"Unknown task: {task}"}


def _key_names(action: Action) -> list[str]:
    if action.type == "keys":
        return [str(key).strip().lower() for key in action.keys if str(key).strip()]
    if action.type == "task" and action.looks_like_key():
        task = (action.task or "").strip()
        if "+" in task:
            return [part.strip().lower() for part in task.split("+") if part.strip()]
        return [task.lower()] if task else []
    return []
