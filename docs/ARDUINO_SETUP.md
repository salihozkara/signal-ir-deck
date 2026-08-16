# Arduino setup

## Hardware

- Arduino Uno, Nano, or compatible board
- 38 kHz IR receiver (VS1838B, TSOP38238, or similar)
- USB cable

```
IR receiver     Arduino
-----------------------
OUT / DATA  →   Pin 11
VCC         →   5V
GND         →   GND
```

Pin order on cheap modules can differ. Check the silkscreen or datasheet.

## Sketch

1. Install [Arduino IDE](https://www.arduino.cc/en/software)
2. Library Manager → install **IRremote** (Arduino-IRremote / shirriff)
3. Open `arduino/arduino_ir_receiver.ino`
4. Select board and COM port, then upload

## Serial test

1. Tools → Serial Monitor, baud **9600**
2. You should see `READY`
3. Press a remote button toward the receiver
4. You should see lines like `IR:FF6897`, then `IR:REPEAT:` while held, then `IR:RELEASE:` when you let go

Close Serial Monitor before connecting SIGNAL. Only one program can use the COM port.

## Troubleshooting

- **No READY**: wrong board/port, or the sketch did not upload
- **No IR lines**: wiring (especially OUT → 11), dead remote batteries, or the receiver facing away from the remote
- **Codes jump around while holding**: that is normal repeat traffic; SIGNAL treats `REPEAT` as hold
- **Library not found**: install IRremote, then restart the IDE

[IRremote documentation](https://github.com/Arduino-IRremote/Arduino-IRremote)
