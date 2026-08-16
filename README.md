# SIGNAL — IR Control Deck

Map any infrared remote to Windows. An Arduino IR receiver talks to a local FastAPI backend; the control deck runs in the browser.

## Features

- Arduino over a COM port, with press / hold / release
- Multiple remote buttons per mapping, multiple actions per press
- Volume, media, keyboard (including F13–F24), browser, system, and app actions
- Key behavior: tap once, repeat, or hold down until release
- System tray and start with Windows
- English and Turkish UI

## Requirements

- Windows
- Python 3.10+
- Arduino with a 38 kHz IR receiver
- Any IR remote

## Setup

```bash
pip install -r requirements.txt
```

Flash `arduino/arduino_ir_receiver.ino` (needs the IRremote library). Wiring: VCC → 5V, GND → GND, OUT → pin 11.

Full hardware notes: [docs/ARDUINO_SETUP.md](docs/ARDUINO_SETUP.md)

## Run

```bash
python run.py
```

- `python run.py --browser` opens the UI in a browser
- `python run.py --no-window` runs the server only

UI: http://127.0.0.1:8765/

## Usage

1. Pick the COM port and connect
2. Add a mapping and capture a remote button
3. Choose the action (and key behavior if it is a keyboard key)
4. Optionally add hold and release actions

Mappings are stored in `ir_config.json`. App settings live in `app_config.json`. Both are created locally and are not part of the repository.

## Layout

```
arduino/     Arduino sketch
src/         FastAPI backend and IR/task engine
web/         Control deck UI
docs/        Arduino setup
run.py       Launcher
```

## License

MIT
