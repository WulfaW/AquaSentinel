// AquaSentinel: the rules that keep the water safe, without any hardware.
//
// The sketch feeds this the time (millis()) and what happened (heartbeat, alarm
// request, reset button); it says what the valve, pump and buzzer must
// do. Plain C++ with no Arduino headers, so the same rules are tested on a laptop
// (app/tests/test_safety.cpp) and run on the STM32.
//
// Times are uint32_t like millis() on the board: they wrap after ~49.7 days, and
// every comparison is a subtraction, which stays correct across the wrap.

#pragma once
#include <stdint.h>

namespace aquasentinel {

const uint32_t HEARTBEAT_TIMEOUT_MS = 6000;  // Linux sends one every ~2 s: three missed ones
const uint32_t BUZZER_PULSE_MS = 500;         // FAILSAFE beep period
const uint32_t DEBOUNCE_MS = 50;
const uint32_t PUMP_PERIOD_MAX_MS = 600000;  // pump pulses: at most one per 10 min

enum State { NORMAL = 0, ALARM = 1, FAILSAFE = 2 };

class Safety {
 public:
  State state() const { return state_; }

  void heartbeat(uint32_t now) {
    lastHeartbeat_ = now;
    heartbeatSeen_ = true;
  }

  bool heartbeatFresh(uint32_t now) const {
    return heartbeatSeen_ && (uint32_t)(now - lastHeartbeat_) < HEARTBEAT_TIMEOUT_MS;
  }

  // The detector on Linux asks to close the water. The alarm is latched and kept
  // through a fail-safe: if Linux freezes during an alarm, or the alarm arrives while
  // the MCU is still in its boot fail-safe, the board shows ALARM again (continuous
  // buzzer, alarm picture) as soon as Linux is back, instead of a fail-safe that one
  // press would clear without anyone knowing an alarm happened. The valve is closed
  // in both states, so this never opens anything.
  void raiseAlarm(uint32_t now) {
    alarmLatched_ = true;
    if (heartbeatFresh(now)) state_ = ALARM;
  }

  bool alarmLatched() const { return alarmLatched_; }

  // A human pressed the button on the device: the only way out of ALARM or FAILSAFE,
  // and only while Linux is alive. Clears the alarm latch. There is deliberately no
  // Bridge RPC for this: nothing on Linux or the network can reopen the valve (#54).
  bool buttonReset(uint32_t now) {
    if (!heartbeatFresh(now)) return false;
    state_ = NORMAL;
    alarmLatched_ = false;
    return true;
  }

  // Every loop(): no fresh heartbeat means Linux crashed, froze or rebooted. With
  // Linux alive again, a latched alarm takes over from the fail-safe (still closed).
  void tick(uint32_t now) {
    if (!heartbeatFresh(now)) {
      state_ = FAILSAFE;
    } else if (state_ == FAILSAFE && alarmLatched_) {
      state_ = ALARM;
    }
  }

  // Pump in pulses: on for on_ms out of every period_ms (the full pump flow would wash the
  // animals through the cell). period_ms 0 means continuous, the default. Settings that would
  // never run the pump, or run it less than once per 10 min, are refused.
  bool setPump(uint32_t on_ms, uint32_t period_ms) {
    if (period_ms > PUMP_PERIOD_MAX_MS || (period_ms && (on_ms == 0 || on_ms > period_ms))) return false;
    pumpOnMs_ = on_ms;
    pumpPeriodMs_ = period_ms;
    return true;
  }

  bool valveOpen() const { return state_ == NORMAL; }
  // The pump runs only while the valve is open: a peristaltic pump is positive-displacement and
  // would build pressure against a closed valve (hoses off, glass unstuck). The valve belongs
  // upstream of the pump and the cell, so ALARM and FAILSAFE both stop the flow.
  bool pumpOn(uint32_t now) const {
    if (state_ != NORMAL) return false;
    return pumpPeriodMs_ == 0 || now % pumpPeriodMs_ < pumpOnMs_;
  }
  // Milliseconds since the pump last stopped: 0 while it runs, or when it never stops (continuous).
  // Linux ignores the animals' speed until the water has settled. Capped at the longest pulse
  // period, which is also the answer when the pump is off for good (ALARM, FAILSAFE).
  uint32_t pumpQuietMs(uint32_t now) const {
    if (state_ != NORMAL) return PUMP_PERIOD_MAX_MS;
    if (pumpPeriodMs_ == 0) return 0;
    uint32_t phase = now % pumpPeriodMs_;
    return phase < pumpOnMs_ ? 0 : phase - pumpOnMs_;
  }
  bool buzzerOn(uint32_t now) const {
    if (state_ == ALARM) return true;
    if (state_ == FAILSAFE) return (now / BUZZER_PULSE_MS) % 2;
    return false;
  }

 private:
  // Boot into FAILSAFE: water stays shut off until Linux is alive and a human resets.
  State state_ = FAILSAFE;
  bool alarmLatched_ = false;  // lost on an MCU restart; main.py sends the alarm again
  uint32_t lastHeartbeat_ = 0;
  bool heartbeatSeen_ = false;
  uint32_t pumpOnMs_ = 0;
  uint32_t pumpPeriodMs_ = 0;  // 0: continuous
};

// Reset button with debounce. Never blocks: a stuck button must not stall the watchdog.
class ResetButton {
 public:
  // Call every loop() with the pin state; true once per press, after it has been
  // held for DEBOUNCE_MS.
  bool pressed(bool down, uint32_t now) {
    if (!down) {
      held_ = false;
      handled_ = false;
      return false;
    }
    if (!held_) {
      held_ = true;
      since_ = now;
    }
    if (!handled_ && (uint32_t)(now - since_) > DEBOUNCE_MS) {
      handled_ = true;
      return true;
    }
    return false;
  }

 private:
  bool held_ = false;
  bool handled_ = false;
  uint32_t since_ = 0;
};

}  // namespace aquasentinel
