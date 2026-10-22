// AquaSentinel — MCU side (STM32U585).
//
// Owns everything that keeps water safe: valve, pump, buzzer and the
// fail-safe watchdog. The Linux side only sends heartbeats and alarm requests;
// if those stop, this sketch closes the valve on its own.
//
// Compiles for arduino:zephyr:unoq; not yet run on hardware. Pins match hardware/wiring/README.md.

#include "Arduino_LED_Matrix.h"
#include "Arduino_RouterBridge.h"
#include <OneWire.h>

// --- Pins -------------------------------------------------------------------
const int PIN_TEMP = 2;      // DS18B20 data, 4.7 kOhm pull-up to 3.3 V
const int PIN_VALVE = 5;      // MOSFET module -> 12 V normally-closed solenoid (HIGH = open)
const int PIN_PUMP = 6;       // MOSFET module -> 12 V peristaltic pump (HIGH = on)
const int PIN_BUZZER = 7;     // NPN transistor -> 5 V active buzzer (HIGH = on)
const int PIN_RESET_BTN = 4;  // Push button to GND, internal pull-up

// --- Timing -----------------------------------------------------------------
const unsigned long HEARTBEAT_TIMEOUT_MS = 10000;  // Linux sends one every ~2 s
const unsigned long BUZZER_PULSE_MS = 500;         // FAILSAFE beep period
const unsigned long DEBOUNCE_MS = 50;
const unsigned long TEMP_PERIOD_MS = 5000;      // one temperature reading every 5 s
const unsigned long TEMP_CONVERSION_MS = 800;   // DS18B20 needs up to 750 ms at 12 bits
const unsigned long ALARM_BLINK_MS = 250;     // fast blink on the LED matrix
const unsigned long FAILSAFE_BLINK_MS = 600;  // slow blink

enum State { NORMAL = 0, ALARM = 1, FAILSAFE = 2 };

// Boot into FAILSAFE: water stays shut off until Linux is alive and a human resets.
State state = FAILSAFE;
unsigned long lastHeartbeatMs = 0;
bool heartbeatSeen = false;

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
  switch (state) {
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

bool heartbeatFresh() {
  return heartbeatSeen && (millis() - lastHeartbeatMs) < HEARTBEAT_TIMEOUT_MS;
}

void applyOutputs() {
  digitalWrite(PIN_VALVE, state == NORMAL ? HIGH : LOW);
  digitalWrite(PIN_PUMP, state == FAILSAFE ? LOW : HIGH);
  if (state != FAILSAFE) {
    digitalWrite(PIN_BUZZER, state == ALARM ? HIGH : LOW);
  }
}

void setState(State next) {
  if (next == state) return;
  state = next;
  applyOutputs();
}

// Leaving ALARM or FAILSAFE always needs a human (button or dashboard),
// and only works while Linux is alive.
void tryReset() {
  if (heartbeatFresh()) setState(NORMAL);
}

// --- Bridge handlers (run in loop() context via provide_safe) ---------------
void heartbeat() {
  lastHeartbeatMs = millis();
  heartbeatSeen = true;
}

void raiseAlarm() {
  if (state == NORMAL) setState(ALARM);
}

void requestReset() {
  tryReset();
}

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
  return state;
}

// --- Main -------------------------------------------------------------------
void setup() {
  // Safe outputs first: Bridge.begin() may block while Linux is still booting.
  pinMode(PIN_VALVE, OUTPUT);
  pinMode(PIN_PUMP, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_RESET_BTN, INPUT_PULLUP);
  applyOutputs();

  matrix.begin();
  matrix.setGrayscaleBits(3);
  toFrame(ART_OK, frameOk);
  toFrame(ART_ALARM, frameAlarm);
  toFrame(ART_FAIL, frameFail);
  memset(frameBlank, 0, sizeof(frameBlank));
  show(frameFail);  // visible while Linux boots and Bridge.begin() waits

  Bridge.begin();
  Bridge.provide_safe("heartbeat", heartbeat);
  Bridge.provide_safe("raise_alarm", raiseAlarm);
  Bridge.provide_safe("request_reset", requestReset);
  Bridge.provide_safe("get_state", getState);
  Bridge.provide_safe("get_temperature", getTemperature);
}

void loop() {
  if (state != FAILSAFE && !heartbeatFresh()) {
    setState(FAILSAFE);
  }

  if (state == FAILSAFE) {
    digitalWrite(PIN_BUZZER, (millis() / BUZZER_PULSE_MS) % 2 ? HIGH : LOW);
  }
  updateMatrix();
  updateTemperature();

  // Non-blocking button: a stuck button must never stall the watchdog.
  static unsigned long pressedSince = 0;
  static bool pressHandled = false;
  if (digitalRead(PIN_RESET_BTN) == LOW) {
    if (pressedSince == 0) pressedSince = millis();
    if (!pressHandled && millis() - pressedSince > DEBOUNCE_MS) {
      tryReset();
      pressHandled = true;
    }
  } else {
    pressedSince = 0;
    pressHandled = false;
  }

}
