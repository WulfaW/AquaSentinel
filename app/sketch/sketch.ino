// AquaSentinel — MCU side (STM32U585).
//
// Owns everything that keeps water safe: valve, pump, buzzer and the
// fail-safe watchdog. The Linux side only sends heartbeats and alarm requests;
// if those stop, this sketch closes the valve on its own.
//
// Compiles for arduino:zephyr:unoq; not yet run on hardware. Pins match hardware/wiring/README.md.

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

enum State { NORMAL = 0, ALARM = 1, FAILSAFE = 2 };

// Boot into FAILSAFE: water stays shut off until Linux is alive and a human resets.
State state = FAILSAFE;
unsigned long lastHeartbeatMs = 0;
bool heartbeatSeen = false;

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
  // TODO: show state on the onboard LED matrix
}
