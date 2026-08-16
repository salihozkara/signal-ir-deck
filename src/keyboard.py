"""Windows keyboard simulation via SendInput."""

from __future__ import annotations

import ctypes
import time
from ctypes import wintypes

INPUT_KEYBOARD = 1
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002

ULONG_PTR = ctypes.c_size_t


class MOUSEINPUT(ctypes.Structure):
    _fields_ = (
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    )


class KEYBDINPUT(ctypes.Structure):
    _fields_ = (
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    )


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = (
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    )


class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = (
            ("mi", MOUSEINPUT),
            ("ki", KEYBDINPUT),
            ("hi", HARDWAREINPUT),
        )

    _anonymous_ = ("_input",)
    _fields_ = (("type", wintypes.DWORD), ("_input", _INPUT))


user32 = ctypes.windll.user32
user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
user32.SendInput.restype = wintypes.UINT

VK_CODES: dict[str, int] = {
    "ctrl": 0x11,
    "control": 0x11,
    "shift": 0x10,
    "alt": 0x12,
    "menu": 0x12,
    "win": 0x5B,
    "lwin": 0x5B,
    "rwin": 0x5C,
    "enter": 0x0D,
    "return": 0x0D,
    "space": 0x20,
    "esc": 0x1B,
    "escape": 0x1B,
    "tab": 0x09,
    "backspace": 0x08,
    "delete": 0x2E,
    "del": 0x2E,
    "home": 0x24,
    "end": 0x23,
    "pageup": 0x21,
    "pagedown": 0x22,
    "up": 0x26,
    "down": 0x28,
    "left": 0x25,
    "right": 0x27,
    "insert": 0x2D,
    "caps": 0x14,
    "capslock": 0x14,
}

for index in range(26):
    VK_CODES[chr(ord("a") + index)] = ord("A") + index
for index in range(10):
    VK_CODES[str(index)] = ord("0") + index
for index in range(1, 25):
    VK_CODES[f"f{index}"] = 0x6F + index

MEDIA_VK = {
    "playpause": 0xB3,
    "play": 0xB3,
    "pause": 0xB3,
    "stop": 0xB2,
    "nexttrack": 0xB0,
    "prevtrack": 0xB1,
    "volumeMute": 0xAD,
    "volumeDown": 0xAE,
    "volumeUp": 0xAF,
    "browserBack": 0xA6,
    "browserForward": 0xA7,
    "browserRefresh": 0xA8,
    "browserStop": 0xA9,
    "browserSearch": 0xAA,
    "browserFavorites": 0xAB,
    "browserHome": 0xAC,
    "launchMail": 0xB4,
    "selectMedia": 0xB5,
    "launchApp1": 0xB6,
    "launchApp2": 0xB7,
}

EXTENDED_KEYS = {
    0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E,
    0x5B, 0x5C, 0xA3, 0xA5,
    *MEDIA_VK.values(),
}


def resolve_vk(name: str) -> int | None:
    key = (name or "").strip().lower()
    if not key:
        return None
    if key in VK_CODES:
        return VK_CODES[key]
    if key in MEDIA_VK:
        return MEDIA_VK[key]
    if len(key) == 1:
        return ord(key.upper())
    return None


def _send(vk: int, up: bool = False) -> None:
    flags = 0
    if vk in EXTENDED_KEYS:
        flags |= KEYEVENTF_EXTENDEDKEY
    if up:
        flags |= KEYEVENTF_KEYUP
    payload = INPUT(type=INPUT_KEYBOARD, ki=KEYBDINPUT(wVk=vk, dwFlags=flags))
    sent = user32.SendInput(1, ctypes.byref(payload), ctypes.sizeof(INPUT))
    if sent != 1:
        raise ctypes.WinError()


def press_key(vk: int) -> None:
    _send(vk, up=False)


def release_key(vk: int) -> None:
    _send(vk, up=True)


def names_to_vks(keys: list[str]) -> list[int]:
    return [code for code in (resolve_vk(key) for key in keys) if code]


def press_keys_down(codes: list[int]) -> None:
    for code in codes:
        press_key(code)
        time.sleep(0.01)


def release_keys(codes: list[int]) -> None:
    for code in reversed(codes):
        release_key(code)
        time.sleep(0.01)


def press_combination(keys: list[str], hold: float = 0.05) -> None:
    codes = names_to_vks(keys)
    press_keys_down(codes)
    time.sleep(hold)
    release_keys(codes)
