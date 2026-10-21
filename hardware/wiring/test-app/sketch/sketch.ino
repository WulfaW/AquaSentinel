// AquaSentinel hardware test — MCU side.
//
// Exposes each part to Python one at a time so the lab team can check the
// wiring step by step. All outputs start OFF. Not the real application.
//
// Compiles for arduino:zephyr:unoq; not yet run on hardware. Pins match hardware/wiring/README.md.

#include "Arduino_RouterBridge.h"
#include <OneWire.h>

const int PIN_TEMP = 2;
const int PIN_BUTTON = 4;
const int PIN_VALVE = 5;
const int PIN_PUMP = 6;
const int PIN_BUZZER = 7;

OneWire probe(PIN_TEMP);

void setValve(int on) { digitalWrite(PIN_VALVE, on ? HIGH : LOW); }
void setPump(int on) { digitalWrite(PIN_PUMP, on ? HIGH : LOW); }
void setBuzzer(int on) { digitalWrite(PIN_BUZZER, on ? HIGH : LOW); }
int readButton() { return digitalRead(PIN_BUTTON) == LOW ? 1 : 0; }

// DS18B20 read without extra libraries beyond OneWire.
// Returns °C, or -127 if no sensor answers, or -126 on a corrupted reading.
float readTemp() {
  if (!probe.reset()) return -127.0;
  probe.skip();
  probe.write(0x44);  // start conversion
  delay(800);         // 12-bit conversion takes up to 750 ms
  if (!probe.reset()) return -127.0;
  probe.skip();
  probe.write(0xBE);  // read scratchpad
  uint8_t data[9];
  for (int i = 0; i < 9; i++) data[i] = probe.read();
  if (OneWire::crc8(data, 8) != data[8]) return -126.0;
  int16_t raw = (int16_t)((data[1] << 8) | data[0]);
  return raw / 16.0;
}

void setup() {
  pinMode(PIN_VALVE, OUTPUT);
  pinMode(PIN_PUMP, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  setValve(0);
  setPump(0);
  setBuzzer(0);

  Bridge.begin();
  Bridge.provide_safe("set_valve", setValve);
  Bridge.provide_safe("set_pump", setPump);
  Bridge.provide_safe("set_buzzer", setBuzzer);
  Bridge.provide_safe("read_button", readButton);
  Bridge.provide_safe("read_temp", readTemp);
}

void loop() {}
