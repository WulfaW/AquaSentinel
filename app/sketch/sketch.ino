// AquaSentinel — MCU side (STM32U585).
//
// Owns everything that keeps water safe: valve, pump, buzzer and the
// fail-safe watchdog. The Linux side only sends heartbeats and alarm requests;
// if those stop, this sketch closes the valve on its own.
//
// Compiles for arduino:zephyr:unoq; not yet run on hardware. Pins match hardware/wiring/README.md.
// The safety rules themselves are in safety.h, tested on a laptop by app/tests/test_safety.cpp.

#include "Arduino_LED_Matrix.h"
#include "Arduino_RouterBridge.h"
#include <OneWire.h>

#include "safety.h"

using namespace aquasentinel;

// --- Pins -------------------------------------------------------------------
const int PIN_TEMP = 2;      // DS18B20 data, 4.7 kOhm pull-up to 3.3 V
const int PIN_VALVE = 5;      // MOSFET module -> 12 V normally-closed solenoid (HIGH = open)
const int PIN_PUMP = 6;       // MOSFET module -> 12 V peristaltic pump (HIGH = on)
const int PIN_BUZZER = 7;     // NPN transistor -> 5 V active buzzer (HIGH = on)
const int PIN_RESET_BTN = 4;  // Push button to GND, internal pull-up

// --- Timing -----------------------------------------------------------------
// Heartbeat timeout, buzzer pulse and debounce are in safety.h.
const unsigned long TEMP_PERIOD_MS = 5000;      // one temperature reading every 5 s
const unsigned long TEMP_CONVERSION_MS = 800;   // DS18B20 needs up to 750 ms at 12 bits
const unsigned long ALARM_BLINK_MS = 250;     // fast blink on the LED matrix
const unsigned long FAILSAFE_BLINK_MS = 600;  // slow blink

// Boots in FAILSAFE: water stays shut off until Linux is alive and a human resets.
Safety safety;
ResetButton resetButton;

// --- Onboard LED matrix (13 x 8) -----------------------------------------------
// The state is visible on the board itself, without the dashboard.
// '#' = LED on. Edit freely; scripts/matrix_preview.py renders these to an image.
const char *const ART_OK[8] = {
  "..###..#...#.",
  ".#...#.#..#..",
  ".#...#.#.#...",
  ".#...#.##....",
  ".#...#.#.#...",
  ".#...#.#..#..",
  "..###..#...#.",
  ".............",
};
const char *const ART_ALARM[8] = {
  "......#......",
  ".....###.....",
  "....##.##....",
  "...###.###...",
  "..####.####..",
  ".###########.",
  "######.######",
  "#############",
};
const char *const ART_FAIL[8] = {
  ".............",
  "###..#..#.#..",
  "#...#.#.#.#..",
  "##..###.#.#..",
  "#...#.#.#.#..",
  "#...#.#.#.###",
  ".............",
  ".............",
};

Arduino_LED_Matrix matrix;
uint8_t frameOk[104], frameAlarm[104], frameFail[104], frameBlank[104];
const uint8_t *shownFrame = nullptr;

void toFrame(const char *const art[8], uint8_t *frame) {
  for (int y = 0; y < 8; y++) {
    for (int x = 0; x < 13; x++) {
      frame[y * 13 + x] = art[y][x] == '#' ? 7 : 0;  // 3-bit grayscale, 7 = full brightness
    }
  }
}

void show(const uint8_t *frame) {
  if (frame == shownFrame) return;
  matrix.draw(frame);
  shownFrame = frame;
}

// Non-blocking: called every loop(). The library's scrolling text would block
// loop() and starve the watchdog, so only fixed pictures are used.
void updateMatrix() {
  unsigned long now = millis();
  switch (safety.state()) {
    case NORMAL:
      show(frameOk);
      break;
    case ALARM:
      show((now / ALARM_BLINK_MS) % 2 ? frameBlank : frameAlarm);
      break;
    case FAILSAFE:
      show((now / FAILSAFE_BLINK_MS) % 2 ? frameBlank : frameFail);
      break;
  }
}

// Written every loop(), so any state change shows on the pins within one loop.
void applyOutputs() {
  unsigned long now = millis();
  digitalWrite(PIN_VALVE, safety.valveOpen() ? HIGH : LOW);
  digitalWrite(PIN_PUMP, safety.pumpOn(now) ? HIGH : LOW);
  digitalWrite(PIN_BUZZER, safety.buzzerOn(now) ? HIGH : LOW);
}

// --- Bridge handlers (run in loop() context via provide_safe) ---------------
void heartbeat() {
  safety.heartbeat(millis());
}

void raiseAlarm() {
  safety.raiseAlarm(millis());
  applyOutputs();
}

// Pump pulses from config.json (pump_on_s, pump_period_s), sent by main.py with every
// heartbeat, so a restarted MCU gets them back within 2 s. Invalid values are refused.
bool setPump(int on_ms, int period_ms) {
  if (on_ms < 0 || period_ms < 0) return false;
  return safety.setPump((uint32_t)on_ms, (uint32_t)period_ms);
}

// No request_reset RPC on purpose: the valve reopens only with the button on the
// device (buttonReset in loop()). A dashboard reset is recorded on Linux and never
// reaches the MCU (#54).

// --- Water temperature (DS18B20) ------------------------------------------------
// Non-blocking: start a conversion, come back 800 ms later to read it, so loop()
// (watchdog, button, matrix) never waits. NAN means no valid reading.
OneWire probe(PIN_TEMP);
float lastTempC = NAN;
unsigned long tempStartedMs = 0;
bool tempConverting = false;

bool startConversion() {
  if (!probe.reset()) return false;  // no sensor answered
  probe.skip();
  probe.write(0x44);
  return true;
}

float readConversion() {
  if (!probe.reset()) return NAN;
  probe.skip();
  probe.write(0xBE);  // read scratchpad
  uint8_t data[9];
  for (int i = 0; i < 9; i++) data[i] = probe.read();
  if (OneWire::crc8(data, 8) != data[8]) return NAN;
  int16_t raw = (int16_t)((data[1] << 8) | data[0]);
  float celsius = raw / 16.0;
  // 85.0 is the power-on value, seen when a conversion didn't really run.
  return (celsius == 85.0f || celsius < -55.0f || celsius > 125.0f) ? NAN : celsius;
}

void updateTemperature() {
  unsigned long now = millis();
  if (tempConverting) {
    if (now - tempStartedMs >= TEMP_CONVERSION_MS) {
      lastTempC = readConversion();
      tempConverting = false;
    }
  } else if (now - tempStartedMs >= TEMP_PERIOD_MS) {
    tempStartedMs = now;
    tempConverting = startConversion();
    if (!tempConverting) lastTempC = NAN;
  }
}

float getTemperature() {
  return lastTempC;
}

int getState() {
  return safety.state();
}

// Lets Linux skip the windows where the pump's flow still moves the animals.
int getPumpQuietMs() {
  return (int)safety.pumpQuietMs(millis());
}

// --- Main -------------------------------------------------------------------
void setup() {
  // Safe outputs first: Bridge.begin() may block while Linux is still booting.
  pinMode(PIN_VALVE, OUTPUT);
  pinMode(PIN_PUMP, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_RESET_BTN, INPUT_PULLUP);
  applyOutputs();

  Bridge.begin();
  Bridge.provide_safe("heartbeat", heartbeat);
  Bridge.provide_safe("raise_alarm", raiseAlarm);
  Bridge.provide_safe("set_pump", setPump);
  Bridge.provide_safe("get_state", getState);
  Bridge.provide_safe("get_pump_quiet_ms", getPumpQuietMs);
  Bridge.provide_safe("get_temperature", getTemperature);

  // LED matrix after the Bridge: the UNO Q datasheet says Linux shows its boot logo on
  // the matrix for ~20-30 s and touching it before the boot ends may affect the MCU.
  // The outputs are already safe (FAILSAFE) above, so the picture can wait.
  matrix.begin();
  matrix.setGrayscaleBits(3);
  toFrame(ART_OK, frameOk);
  toFrame(ART_ALARM, frameAlarm);
  toFrame(ART_FAIL, frameFail);
  memset(frameBlank, 0, sizeof(frameBlank));
  show(frameFail);
}

void loop() {
  unsigned long now = millis();
  safety.tick(now);  // no fresh heartbeat -> FAILSAFE
  if (resetButton.pressed(digitalRead(PIN_RESET_BTN) == LOW, now)) {
    safety.buttonReset(now);
  }
  applyOutputs();
  updateMatrix();
  updateTemperature();
}
