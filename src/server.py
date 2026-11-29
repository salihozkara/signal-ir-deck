"""FastAPI application serving the IR control deck."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from src import catalog
from src.apps import common_apps
from src.config import ConfigStore
from src.executor import TaskExecutor
from src.ir_controller import IRController
from src.models import Action, ButtonMapping, normalize_ir_code, parse_actions, parse_ir_bindings
from src import startup

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


class Hub:
    def __init__(self) -> None:
        self.clients: set[WebSocket] = set()
        self.loop: Optional[asyncio.AbstractEventLoop] = None

    def bind(self, loop: asyncio.AbstractEventLoop) -> None:
        self.loop = loop

    async def register(self, ws: WebSocket) -> None:
        await ws.accept()
        self.clients.add(ws)

    def discard(self, ws: WebSocket) -> None:
        self.clients.discard(ws)

    def emit(self, payload: dict[str, Any]) -> None:
        if not self.loop:
            return
        asyncio.run_coroutine_threadsafe(self._broadcast(payload), self.loop)

    async def _broadcast(self, payload: dict[str, Any]) -> None:
        stale: list[WebSocket] = []
        for client in list(self.clients):
            try:
                await client.send_json(payload)
            except Exception:
                stale.append(client)
        for client in stale:
            self.clients.discard(client)


hub = Hub()
store = ConfigStore()


def log_message(message: str, level: str = "info") -> None:
    hub.emit({"type": "log", "message": message, "level": level})


def on_ir_event(event: str, code: str) -> None:
    hub.emit({"type": "ir", "event": event, "code": code, "learning": controller.learning})
    if event == "learn":
        hub.emit({"type": "learned", "code": code})
        hub.emit({"type": "state", **snapshot()})
        return
    if event in ("press", "release"):
        executor.release_held(code)
    button = store.get_button(code)
    if not button:
        log_message(f"Unmapped {code}", "warn")
        return
    if not button.enabled:
        log_message(f"Disabled: {button.name}", "warn")
        return
    actions = button.actions_for(event)
    if not actions:
        return
    result = executor.execute_many(actions, event=event, confirm_shutdown=False, ir_code=code)
    if result.get("needs_confirm"):
        hub.emit({"type": "confirm_shutdown", "code": code, "name": button.name})
        return
    if result.get("volume"):
        hub.emit({"type": "volume", **result["volume"]})
    if result.get("audio"):
        hub.emit({"type": "audio", "audio": result["audio"]})
        hub.emit({"type": "state", **snapshot()})
    if result.get("ok"):
        hub.emit({"type": "fired", "code": code, "name": button.name, "event": event})


controller = IRController(on_event=on_ir_event, log=log_message)
executor = TaskExecutor(log=log_message)


async def _auto_connect() -> None:
    port = store.app.get("last_port") or ""
    if not port:
        return
    baudrate = int(store.app.get("baudrate") or 9600)
    for attempt in range(8):
        if controller.connected:
            return
        ok = await asyncio.to_thread(controller.connect, port, baudrate)
        if ok:
            hub.emit({"type": "state", **snapshot()})
            return
        await asyncio.sleep(2)
    log_message(f"Auto-connect failed: {port}", "warn")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    hub.bind(asyncio.get_running_loop())
    if store.app.get("auto_connect") and store.app.get("last_port"):
        asyncio.create_task(_auto_connect())
    yield
    executor.release_all()
    controller.disconnect()


app = FastAPI(title="SIGNAL", version="4.0.0", lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


class ConnectBody(BaseModel):
    port: str
    baudrate: Optional[int] = None


class SettingsBody(BaseModel):
    language: Optional[str] = None
    last_port: Optional[str] = None
    auto_connect: Optional[bool] = None
    start_with_windows: Optional[bool] = None
    baudrate: Optional[int] = None


class ActionBody(BaseModel):
    type: str
    task: Optional[str] = None
    keys: list[str] = Field(default_factory=list)
    path: Optional[str] = None
    args: list[str] = Field(default_factory=list)
    admin: bool = False
    code: Optional[str] = None
    kind: Optional[str] = None
    device_id: Optional[str] = None
    key_mode: Optional[str] = None


class IrCodeBody(BaseModel):
    code: str = ""
    note: Optional[str] = ""


class ButtonBody(BaseModel):
    ir_code: Optional[str] = ""
    ir_codes: Optional[list[IrCodeBody]] = None
    name: str
    enabled: bool = True
    description: Optional[str] = ""
    on_press: Optional[list[ActionBody]] = None
    on_hold: Optional[list[ActionBody]] = None
    on_release: Optional[list[ActionBody]] = None

    @field_validator("ir_codes", mode="before")
    @classmethod
    def wrap_codes(cls, value):
        if value is None:
            return None
        items = value if isinstance(value, list) else [value]
        wrapped = []
        for item in items:
            if isinstance(item, str):
                wrapped.append({"code": item, "note": ""})
            else:
                wrapped.append(item)
        return wrapped

    @field_validator("on_press", "on_hold", "on_release", mode="before")
    @classmethod
    def wrap_actions(cls, value):
        if value is None:
            return None
        if isinstance(value, list):
            return value
        return [value]


class TestBody(BaseModel):
    event: str = "press"
    confirm_shutdown: bool = False


def snapshot() -> dict[str, Any]:
    volume = executor.volume.get()
    settings = dict(store.app)
    settings["start_with_windows"] = startup.is_enabled()
    return {
        "connected": controller.connected,
        "port": controller.port,
        "ports": controller.list_ports(),
        "learning": controller.learning,
        "last_code": controller.last_code,
        "settings": settings,
        "volume": volume,
        "audio": executor.router.snapshot(),
        "buttons": [button.to_dict() | {"summary": button.summary()} for button in store.list_buttons()],
    }


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/state")
def get_state() -> dict[str, Any]:
    return snapshot()


@app.get("/api/catalog")
def get_catalog() -> dict[str, Any]:
    return catalog.as_dict()


@app.get("/api/apps")
def get_apps() -> dict[str, Any]:
    return {"apps": common_apps()}


@app.post("/api/connect")
def connect(body: ConnectBody) -> dict[str, Any]:
    baudrate = body.baudrate or int(store.app.get("baudrate") or 9600)
    ok = controller.connect(body.port, baudrate=baudrate)
    if not ok:
        raise HTTPException(status_code=400, detail="Connection failed")
    store.set_last_port(body.port)
    hub.emit({"type": "state", **snapshot()})
    return snapshot()


@app.post("/api/disconnect")
def disconnect() -> dict[str, Any]:
    executor.release_all()
    controller.disconnect()
    hub.emit({"type": "state", **snapshot()})
    return snapshot()


@app.post("/api/learn/start")
def learn_start() -> dict[str, Any]:
    if not controller.connected:
        raise HTTPException(status_code=400, detail="Arduino is not connected")
    controller.start_learning()
    hub.emit({"type": "state", **snapshot()})
    return {"ok": True, "learning": True}


@app.post("/api/learn/stop")
def learn_stop() -> dict[str, Any]:
    controller.stop_learning()
    hub.emit({"type": "state", **snapshot()})
    return {"ok": True, "learning": False}


@app.post("/api/settings")
def update_settings(body: SettingsBody) -> dict[str, Any]:
    patch = body.model_dump(exclude_none=True)
    if patch.get("start_with_windows"):
        patch["auto_connect"] = True
        if not patch.get("last_port"):
            patch["last_port"] = controller.port or store.app.get("last_port") or ""
    store.update_settings(patch)
    if "start_with_windows" in patch:
        try:
            startup.set_enabled(bool(patch["start_with_windows"]))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    hub.emit({"type": "state", **snapshot()})
    return snapshot()


def _actions_from_body(items: Optional[list[ActionBody]]) -> list[Action]:
    if not items:
        return []
    return parse_actions([item.model_dump(exclude_none=True) for item in items])


def _button_from_body(body: ButtonBody) -> ButtonMapping:
    bindings = parse_ir_bindings(
        [item.model_dump() for item in (body.ir_codes or [])],
        body.ir_code,
    )
    if not bindings:
        raise HTTPException(status_code=400, detail="IR code is required")
    return ButtonMapping(
        bindings=bindings,
        name=body.name.strip() or "Unnamed",
        enabled=body.enabled,
        description=body.description or "",
        on_press=_actions_from_body(body.on_press),
        on_hold=_actions_from_body(body.on_hold),
        on_release=_actions_from_body(body.on_release),
    )


def _ensure_codes_free(button: ButtonMapping, ignore_primary: Optional[str] = None) -> None:
    ignore = normalize_ir_code(ignore_primary or "")
    for code in button.ir_codes:
        other = store.get_button(code)
        if other and other.ir_code != ignore:
            raise HTTPException(status_code=409, detail="This IR code is already mapped")


@app.post("/api/buttons")
def create_button(body: ButtonBody) -> dict[str, Any]:
    button = _button_from_body(body)
    _ensure_codes_free(button)
    store.upsert_button(button)
    hub.emit({"type": "state", **snapshot()})
    return snapshot()


@app.put("/api/buttons/{ir_code}")
def update_button(ir_code: str, body: ButtonBody) -> dict[str, Any]:
    existing = store.get_button(ir_code)
    if not existing:
        raise HTTPException(status_code=404, detail="Button not found")
    button = _button_from_body(body)
    _ensure_codes_free(button, ignore_primary=existing.ir_code)
    if button.ir_code != existing.ir_code:
        store.remove_button(existing.ir_code)
    store.upsert_button(button)
    hub.emit({"type": "state", **snapshot()})
    return snapshot()


@app.delete("/api/buttons/{ir_code}")
def delete_button(ir_code: str) -> dict[str, Any]:
    if not store.remove_button(ir_code):
        raise HTTPException(status_code=404, detail="Button not found")
    hub.emit({"type": "state", **snapshot()})
    return snapshot()


@app.post("/api/buttons/{ir_code}/test")
def test_button(ir_code: str, body: TestBody) -> dict[str, Any]:
    button = store.get_button(ir_code)
    if not button:
        raise HTTPException(status_code=404, detail="Button not found")
    actions = button.actions_for(body.event)
    result = executor.execute_many(
        actions,
        event=body.event,
        confirm_shutdown=body.confirm_shutdown,
        ir_code=ir_code,
        test=True,
    )
    if result.get("volume"):
        hub.emit({"type": "volume", **result["volume"]})
    if result.get("audio"):
        hub.emit({"type": "audio", "audio": result["audio"]})
        hub.emit({"type": "state", **snapshot()})
    return result


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket) -> None:
    await hub.register(ws)
    await ws.send_json({"type": "state", **snapshot()})
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        hub.discard(ws)
    except Exception:
        hub.discard(ws)
