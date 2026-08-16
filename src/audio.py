"""Windows audio: volume, default devices, and microphone mute."""

from __future__ import annotations

import subprocess
from typing import Optional

from ctypes import POINTER, cast, windll

from comtypes import CLSCTX_ALL
from pycaw.constants import DEVICE_STATE, EDataFlow, ERole
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


def _co_init() -> None:
    try:
        windll.ole32.CoInitialize(None)
    except Exception:
        pass


def _device_name(device) -> str:
    try:
        name = device.FriendlyName
        if name:
            return str(name)
    except Exception:
        pass
    return str(getattr(device, "id", "Unknown"))


def _as_device(raw):
    if raw is None:
        return None
    if hasattr(raw, "EndpointVolume") or hasattr(raw, "FriendlyName"):
        return raw
    try:
        return AudioUtilities.CreateDevice(raw)
    except Exception:
        return None


class VolumeControl:
    def __init__(self) -> None:
        self._endpoint: Optional[object] = None
        self._error: Optional[str] = None
        self._connect()

    def _connect(self) -> None:
        _co_init()
        try:
            device = _as_device(AudioUtilities.GetSpeakers())
            if device is None:
                raise RuntimeError("No playback device")
            if hasattr(device, "EndpointVolume"):
                self._endpoint = device.EndpointVolume
            else:
                interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self._endpoint = cast(interface, POINTER(IAudioEndpointVolume))
            self._error = None
        except Exception as exc:
            self._endpoint = None
            self._error = str(exc)

    def available(self) -> bool:
        if self._endpoint is None:
            self._connect()
        return self._endpoint is not None

    def get(self) -> dict:
        if not self.available():
            return {"level": None, "muted": None, "available": False, "error": self._error}
        try:
            level = float(self._endpoint.GetMasterVolumeLevelScalar())
            muted = bool(self._endpoint.GetMute())
            return {"level": round(level, 3), "muted": muted, "available": True}
        except Exception as exc:
            self._endpoint = None
            self._error = str(exc)
            return {"level": None, "muted": None, "available": False, "error": self._error}

    def change(self, amount: float) -> dict:
        state = self.get()
        if not state["available"] or state["level"] is None:
            return state
        new_level = max(0.0, min(1.0, state["level"] + amount))
        try:
            self._endpoint.SetMasterVolumeLevelScalar(new_level, None)
        except Exception:
            return self.get()
        return self.get()

    def toggle_mute(self) -> dict:
        state = self.get()
        if not state["available"]:
            return state
        try:
            self._endpoint.SetMute(not state["muted"], None)
        except Exception:
            return self.get()
        return self.get()


class AudioRouter:
    """List and switch default playback / recording devices."""

    def list_devices(self, kind: str) -> list[dict[str, str]]:
        _co_init()
        flow = EDataFlow.eRender.value if kind == "output" else EDataFlow.eCapture.value
        current = self.current(kind)
        items: list[dict[str, str]] = []
        try:
            devices = AudioUtilities.GetAllDevices(
                data_flow=flow,
                device_state=DEVICE_STATE.ACTIVE.value,
            )
        except Exception:
            return items
        for device in devices:
            device_id = str(getattr(device, "id", "") or "")
            if not device_id:
                continue
            items.append(
                {
                    "id": device_id,
                    "name": _device_name(device),
                    "kind": kind,
                    "active": bool(current and current.get("id") == device_id),
                }
            )
        items.sort(key=lambda item: item["name"].lower())
        return items

    def current(self, kind: str) -> Optional[dict[str, str]]:
        _co_init()
        try:
            if kind == "output":
                device = _as_device(AudioUtilities.GetSpeakers())
            else:
                device = _as_device(AudioUtilities.GetMicrophone())
        except Exception:
            return None
        if device is None:
            return None
        return {"id": str(device.id), "name": _device_name(device), "kind": kind}

    def set_default(self, device_id: str, kind: str) -> dict:
        _co_init()
        if not device_id:
            raise ValueError("Device id is empty")
        AudioUtilities.SetDefaultDevice(
            device_id,
            roles=[ERole.eConsole, ERole.eMultimedia, ERole.eCommunications],
        )
        current = self.current(kind)
        return current or {"id": device_id, "name": device_id, "kind": kind}

    def cycle(self, kind: str) -> dict:
        devices = self.list_devices(kind)
        if not devices:
            raise RuntimeError("No audio devices found")
        current = self.current(kind)
        current_id = (current or {}).get("id")
        index = 0
        for i, device in enumerate(devices):
            if device["id"] == current_id:
                index = (i + 1) % len(devices)
                break
        chosen = devices[index]
        return self.set_default(chosen["id"], kind)

    def mic_mute_state(self) -> dict:
        _co_init()
        try:
            device = _as_device(AudioUtilities.GetMicrophone())
            if device is None:
                return {"muted": None, "available": False}
            volume = device.EndpointVolume
            return {"muted": bool(volume.GetMute()), "available": True}
        except Exception:
            return {"muted": None, "available": False}

    def toggle_mic_mute(self) -> dict:
        _co_init()
        device = _as_device(AudioUtilities.GetMicrophone())
        if device is None:
            raise RuntimeError("No microphone")
        volume = device.EndpointVolume
        muted = bool(volume.GetMute())
        volume.SetMute(not muted, None)
        return {"muted": not muted, "available": True}

    def snapshot(self) -> dict:
        output = self.current("output")
        inp = self.current("input")
        mic = self.mic_mute_state()
        return {
            "output": output,
            "input": inp,
            "outputs": self.list_devices("output"),
            "inputs": self.list_devices("input"),
            "mic_muted": mic.get("muted"),
        }


def monitor_off() -> None:
    hwnd_broadcast = 0xFFFF
    wm_syscommand = 0x0112
    sc_monitorpower = 0xF170
    windll.user32.SendMessageW(hwnd_broadcast, wm_syscommand, sc_monitorpower, 2)


def _read_brightness() -> Optional[int]:
    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "(Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightness).CurrentBrightness",
        ],
        capture_output=True,
        text=True,
        timeout=6,
        check=False,
    )
    text = (result.stdout or "").strip().splitlines()
    if not text:
        return None
    try:
        return int(float(text[0]))
    except ValueError:
        return None


def change_brightness(delta: int) -> int:
    current = _read_brightness()
    if current is None:
        raise RuntimeError("Brightness control is not available on this display")
    target = max(0, min(100, current + delta))
    script = (
        "$m = Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightnessMethods; "
        f"$m | Invoke-CimMethod -MethodName WmiSetBrightness -Arguments @{{Brightness={target}; Timeout=1}} | Out-Null"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        capture_output=True,
        text=True,
        timeout=6,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError((result.stderr or "Failed to set brightness").strip())
    return target


def open_sound_settings() -> None:
    subprocess.Popen(["cmd", "/c", "start", "ms-settings:sound"], shell=False)
