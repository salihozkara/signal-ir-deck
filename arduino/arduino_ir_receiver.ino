/**
 * SIGNAL IR receiver
 *
 * Sends decoded IR codes to the PC over serial at 9600 baud.
 * Protocol: READY, IR:<hex>, IR:REPEAT:<hex>, IR:RELEASE:<hex>
 *
 * Library: IRremote (Arduino IDE Library Manager)
 * Wiring: OUT -> pin 11, VCC -> 5V, GND -> GND
 */

#include <IRremote.h>

const int IR_PIN = 11;
const unsigned long RELEASE_TIMEOUT = 175;

unsigned long lastSignalTime = 0;
bool buttonPressed = false;
uint32_t lastCode = 0;

void setup() {
  Serial.begin(9600);
  pinMode(13, OUTPUT);
  digitalWrite(13, LOW);
  IrReceiver.begin(IR_PIN, DISABLE_LED_FEEDBACK);
  Serial.println("READY");
}

void loop() {
  if (IrReceiver.decode()) {
    lastSignalTime = millis();

    if (IrReceiver.decodedIRData.flags & IRDATA_FLAGS_IS_REPEAT) {
      Serial.print("IR:REPEAT:");
      Serial.println(lastCode, HEX);
      buttonPressed = true;
    } else {
      uint32_t code = IrReceiver.decodedIRData.decodedRawData;
      if (code == 0 || code == 0xFFFFFFFF) {
        code = IrReceiver.decodedIRData.command;
      }
      lastCode = code;
      buttonPressed = true;
      Serial.print("IR:");
      Serial.println(code, HEX);
    }

    IrReceiver.resume();
  }

  if (buttonPressed && (millis() - lastSignalTime > RELEASE_TIMEOUT)) {
    Serial.print("IR:RELEASE:");
    Serial.println(lastCode, HEX);
    buttonPressed = false;
    lastCode = 0;
  }
}