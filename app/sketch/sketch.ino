// AquaSentinel — MCU side (STM32U585).
//
// Owns everything that keeps water safe: valve, pump, buzzer and the
// fail-safe watchdog. The Linux side only sends heartbeats and alarm requests;
// if those stop, this sketch closes the valve on its own.
//
// Compiles for arduino:zephyr:unoq; not yet run on hardware. Pins match hardware/wiring/README.md.

#include "Arduino_LED_Matrix.h"
#include "Arduino_RouterBridge.h"

// --- Pins -------------------------------------------------------------------
// D2 is reserved for the DS18B20 temperature probe (not read here yet).
const int PIN_VALVE = 5;      // MOSFET module -> 12 V normally-closed solenoid (HIGH = open)
const int PIN_PUMP = 6;       // MOSFET module -> 12 V peristaltic pump (HIGH = on)
const int PIN_BUZZER = 7;     // NPN transistor -> 5 V active buzzer (HIGH = on)
const int PIN_RESET_BTN = 4;  // Push button to GND, internal pull-up

// --- Timing -----------------------------------------------------------------
const unsigned long HEARTBEAT_TIMEOUT_MS = 10000;  // Linux sends one every ~2 s
const unsigned long BUZZER_PULSE_MS = 500;         // FAILSAFE beep period
const unsigned long DEBOUNCE_MS = 50;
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
}

void loop() {
  if (state != FAILSAFE && !heartbeatFresh()) {
    setState(FAILSAFE);
  }

  if (state == FAILSAFE) {
    digitalWrite(PIN_BUZZER, (millis() / BUZZER_PULSE_MS) % 2 ? HIGH : LOW);
  }
  updateMatrix();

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

  // TODO: DS18B20 temperature -> Bridge.notify("temperature", celsius)
}
