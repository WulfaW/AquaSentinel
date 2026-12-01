// Laptop tests for the microcontroller's safety rules (app/sketch/safety.h).
// No hardware and no test framework needed:
//   g++ -std=c++17 -Wall -Wextra -Werror app/tests/test_safety.cpp -o test_safety && ./test_safety
// (scripts/test-firmware.sh does exactly this; CI runs it on every PR.)

#include <cstdio>

#include "../sketch/safety.h"

using namespace aquasentinel;

static int failures = 0;
static int checks = 0;

#define CHECK(cond)                                                     \
  do {                                                                  \
    checks++;                                                           \
    if (!(cond)) {                                                      \
      failures++;                                                       \
      std::printf("  FAIL line %d: %s\n", __LINE__, #cond);             \
    }                                                                   \
  } while (0)

#define TEST(name) static void name()
#define RUN(name)                   \
  do {                              \
    int before = failures;          \
    name();                         \
    std::printf("%s  %s\n", failures == before ? "PASS" : "FAIL", #name); \
  } while (0)

static bool waterOff(const Safety &s) { return !s.valveOpen(); }

// A controller that went through the normal start: Linux alive, human reset.
static Safety running(uint32_t now) {
  Safety s;
  s.heartbeat(now);
  s.buttonReset(now);
  return s;
}

TEST(boots_with_water_off) {
  Safety s;
  CHECK(s.state() == FAILSAFE);
  CHECK(waterOff(s));
  CHECK(!s.pumpOn(0));
}

TEST(reset_before_any_heartbeat_is_refused) {
  Safety s;
  CHECK(!s.buttonReset(100));
  CHECK(s.state() == FAILSAFE && waterOff(s));
}

TEST(heartbeats_alone_never_open_the_valve) {
  Safety s;
  for (uint32_t t = 0; t < 60000; t += 2000) {
    s.heartbeat(t);
    s.tick(t);
  }
  CHECK(s.state() == FAILSAFE && waterOff(s));
}

TEST(heartbeat_plus_human_reset_opens_the_valve) {
  Safety s;
  s.heartbeat(1000);
  CHECK(s.buttonReset(1500));
  CHECK(s.state() == NORMAL);
  CHECK(s.valveOpen() && s.pumpOn(0) && !s.buzzerOn(1500));
}

TEST(silent_linux_closes_the_valve_after_the_timeout) {
  Safety s = running(1000);
  s.tick(1000 + HEARTBEAT_TIMEOUT_MS - 1);
  CHECK(s.state() == NORMAL);  // one ms short of the timeout: still fine
  s.tick(1000 + HEARTBEAT_TIMEOUT_MS);
  CHECK(s.state() == FAILSAFE);  // timeout reached: fail-safe
  CHECK(waterOff(s) && !s.pumpOn(0));
}

TEST(regular_heartbeats_keep_it_running) {
  Safety s = running(0);
  for (uint32_t t = 0; t < 3600000; t += 2000) {  // one hour
    s.heartbeat(t);
    s.tick(t + 1999);
  }
  CHECK(s.state() == NORMAL);
}

TEST(alarm_closes_the_valve_and_sounds) {
  Safety s = running(0);
  s.raiseAlarm(0);
  CHECK(s.state() == ALARM);
  CHECK(waterOff(s));
  CHECK(!s.pumpOn(0));  // never pump against the closed valve
  CHECK(s.buzzerOn(0) && s.buzzerOn(BUZZER_PULSE_MS));  // continuous
}

TEST(alarm_is_latched_while_linux_runs) {
  Safety s = running(0);
  s.raiseAlarm(0);
  for (uint32_t t = 0; t < 600000; t += 2000) {
    s.heartbeat(t);
    s.tick(t);
  }
  CHECK(s.state() == ALARM);  // ten minutes later: still closed, nothing clears it by itself
}

TEST(alarm_needs_a_reset_with_linux_alive) {
  Safety s = running(0);
  s.raiseAlarm(0);
  s.heartbeat(5000);
  CHECK(s.buttonReset(6000));
  CHECK(s.state() == NORMAL && s.valveOpen());
}

TEST(reset_with_stale_heartbeat_is_refused) {
  Safety s = running(0);
  s.raiseAlarm(0);
  CHECK(!s.buttonReset(HEARTBEAT_TIMEOUT_MS + 1));
  CHECK(s.state() == ALARM && waterOff(s));
}

TEST(alarm_then_linux_lost_becomes_failsafe) {
  Safety s = running(0);
  s.raiseAlarm(0);
  s.tick(HEARTBEAT_TIMEOUT_MS);
  CHECK(s.state() == FAILSAFE && waterOff(s) && !s.pumpOn(0));
}

// The boot fail-safe with Linux alive: an alarm shows as ALARM (valve still closed),
// so the person at the button sees an alarm, not a fail-safe.
TEST(alarm_during_boot_failsafe_shows_as_alarm) {
  Safety s;
  s.heartbeat(0);
  s.raiseAlarm(0);
  CHECK(s.state() == ALARM && waterOff(s) && !s.pumpOn(0));
  CHECK(s.buzzerOn(0) && s.buzzerOn(BUZZER_PULSE_MS));
}

// An alarm request with Linux silent (a late, queued call) is remembered but the board
// stays in FAILSAFE until heartbeats are fresh again; then ALARM.
TEST(alarm_with_stale_heartbeat_is_latched_and_shown_when_linux_returns) {
  Safety s = running(0);
  s.tick(HEARTBEAT_TIMEOUT_MS);
  CHECK(s.state() == FAILSAFE);
  s.raiseAlarm(HEARTBEAT_TIMEOUT_MS + 100);
  CHECK(s.state() == FAILSAFE && s.alarmLatched());
  s.heartbeat(20000);
  s.tick(20000);
  CHECK(s.state() == ALARM && waterOff(s));
}

// Linux freezes during an alarm and comes back: ALARM again, not a fail-safe that one
// press would clear without anyone knowing an alarm happened.
TEST(alarm_survives_a_linux_freeze) {
  Safety s = running(0);
  s.raiseAlarm(0);
  s.tick(HEARTBEAT_TIMEOUT_MS);
  CHECK(s.state() == FAILSAFE && waterOff(s));
  for (uint32_t t = 30000; t < 120000; t += 2000) {
    s.heartbeat(t);
    s.tick(t);
    CHECK(s.state() == ALARM && waterOff(s) && !s.pumpOn(t));
  }
  CHECK(s.buttonReset(120000));
  CHECK(s.state() == NORMAL && !s.alarmLatched());
}

// While Linux is still silent the button can't clear the latch either.
TEST(button_during_failsafe_keeps_the_alarm_latch) {
  Safety s = running(0);
  s.raiseAlarm(0);
  s.tick(HEARTBEAT_TIMEOUT_MS);
  CHECK(!s.buttonReset(HEARTBEAT_TIMEOUT_MS + 10));
  CHECK(s.alarmLatched());
}

// A fail-safe without any alarm stays a fail-safe when Linux returns (no false ALARM).
TEST(failsafe_without_alarm_does_not_become_alarm) {
  Safety s = running(0);
  s.tick(HEARTBEAT_TIMEOUT_MS);
  s.heartbeat(30000);
  s.tick(30000);
  CHECK(s.state() == FAILSAFE && !s.alarmLatched());
}

// After a button reset a new alarm latches again from scratch.
TEST(alarm_after_reset_latches_again) {
  Safety s = running(0);
  s.raiseAlarm(0);
  s.heartbeat(2000);
  CHECK(s.buttonReset(2000));
  s.raiseAlarm(3000);
  CHECK(s.state() == ALARM && s.alarmLatched());
}

// Nothing but heartbeats, alarms, pump settings and the button touches the state:
// a long run of every Bridge call except the button never reopens the valve.
TEST(no_bridge_call_reopens_after_an_alarm) {
  Safety s = running(0);
  s.raiseAlarm(0);
  for (uint32_t t = 0; t < 3600000; t += 2000) {
    s.heartbeat(t);
    s.setPump(3000, 60000);
    s.raiseAlarm(t);
    s.tick(t);
    CHECK(waterOff(s) && !s.pumpOn(t));
  }
}

TEST(linux_coming_back_does_not_reopen_by_itself) {
  Safety s = running(0);
  s.tick(HEARTBEAT_TIMEOUT_MS);  // Linux rebooting
  CHECK(s.state() == FAILSAFE);
  for (uint32_t t = 30000; t < 120000; t += 2000) {  // back and sending heartbeats
    s.heartbeat(t);
    s.tick(t);
  }
  CHECK(s.state() == FAILSAFE && waterOff(s));
  CHECK(s.buttonReset(120000));  // only a human reopens it
  CHECK(s.state() == NORMAL);
}

TEST(failsafe_buzzer_pulses) {
  Safety s;
  CHECK(!s.buzzerOn(0));
  CHECK(s.buzzerOn(BUZZER_PULSE_MS));
  CHECK(!s.buzzerOn(2 * BUZZER_PULSE_MS));
}

TEST(millis_wraparound_after_49_days) {
  const uint32_t nearEnd = 0xFFFFFFFFu - 3000;  // 3 s before millis() wraps to 0
  Safety s = running(nearEnd);
  s.tick(nearEnd + 5000);  // wrapped: now = 1999, heartbeat 5 s ago
  CHECK(s.state() == NORMAL);
  s.tick(nearEnd + HEARTBEAT_TIMEOUT_MS);  // wrapped, 10 s since the heartbeat
  CHECK(s.state() == FAILSAFE);
  s.heartbeat(nearEnd + 12000);
  CHECK(s.buttonReset(nearEnd + 13000));
}

TEST(button_bounce_is_ignored) {
  ResetButton b;
  bool fired = false;
  for (uint32_t t = 0; t < 40; t += 5) fired |= b.pressed(t % 10 == 0, 1000 + t);  // chatter < 50 ms
  fired |= b.pressed(false, 1045);
  CHECK(!fired);
}

TEST(button_held_fires_once) {
  ResetButton b;
  int fired = 0;
  for (uint32_t t = 0; t <= 5000; t += 10) fired += b.pressed(true, t);  // held for 5 s
  CHECK(fired == 1);
  b.pressed(false, 5010);
  for (uint32_t t = 6000; t <= 6100; t += 10) fired += b.pressed(true, t);  // pressed again
  CHECK(fired == 2);
}

// Debounce is timed from the first moment the button is down, also when that is millis() == 0.
TEST(button_debounce_timed_from_first_contact_even_at_zero) {
  ResetButton b;
  CHECK(!b.pressed(true, 0));
  CHECK(!b.pressed(true, 10));
  CHECK(!b.pressed(true, DEBOUNCE_MS));      // exactly 50 ms: not yet
  CHECK(b.pressed(true, DEBOUNCE_MS + 1));   // 51 ms after first contact
}

TEST(button_works_across_millis_wraparound) {
  ResetButton b;
  int fired = 0;
  for (uint32_t i = 0; i <= 10; i++) fired += b.pressed(true, 0xFFFFFFF0u + i * 10);
  CHECK(fired == 1);
}

TEST(pump_runs_continuously_by_default) {
  Safety s = running(0);
  for (uint32_t t = 0; t < 120000; t += 250) CHECK(s.pumpOn(t));
}

TEST(pump_pulses_when_set) {
  Safety s = running(0);
  CHECK(s.setPump(3000, 60000));  // 3 s every minute
  int on = 0;
  for (uint32_t t = 0; t < 600000; t += 100) on += s.pumpOn(t);
  CHECK(on == 10 * 30);  // 3 s of every 60 s, sampled every 0.1 s, over 10 min
  CHECK(s.pumpOn(0) && s.pumpOn(2999) && !s.pumpOn(3000) && !s.pumpOn(59999) && s.pumpOn(60000));
}

TEST(pump_never_runs_in_failsafe) {
  Safety s;
  s.setPump(60000, 60000);
  for (uint32_t t = 0; t < 120000; t += 500) CHECK(!s.pumpOn(t));
}

TEST(pump_stops_in_an_alarm) {
  Safety s = running(0);
  s.setPump(3000, 60000);
  CHECK(s.pumpOn(1000));  // mid-pulse, valve open
  s.raiseAlarm(0);
  CHECK(!s.pumpOn(1000));  // same instant, alarm: stopped at once
  CHECK(!s.pumpOn(60000 + 1000));  // and no pulse comes later
  s.heartbeat(5000);
  CHECK(s.buttonReset(5000));
  CHECK(s.pumpOn(60000 + 1000));  // a human reset brings the pulses back
}

TEST(pump_quiet_time_counts_from_the_end_of_a_pulse) {
  Safety s = running(0);
  s.setPump(3000, 60000);
  CHECK(s.pumpQuietMs(0) == 0 && s.pumpQuietMs(2999) == 0);  // pumping
  CHECK(s.pumpQuietMs(3000) == 0);  // just stopped
  CHECK(s.pumpQuietMs(8000) == 5000);
  CHECK(s.pumpQuietMs(59999) == 56999);
  CHECK(s.pumpQuietMs(60000) == 0);  // next pulse
  s.raiseAlarm(0);
  CHECK(s.pumpQuietMs(0) == PUMP_PERIOD_MAX_MS);  // off for good: water is still
}

TEST(pump_quiet_time_is_zero_when_continuous) {
  Safety s = running(0);
  CHECK(s.pumpQuietMs(123456) == 0);
}

TEST(bad_pump_settings_are_refused) {
  Safety s = running(0);
  CHECK(s.setPump(3000, 60000));
  CHECK(!s.setPump(0, 60000));        // would never run: animals without fresh water
  CHECK(!s.setPump(70000, 60000));    // on longer than the period
  CHECK(!s.setPump(1000, 3600000));   // once an hour is too rare
  CHECK(s.pumpOn(0) && !s.pumpOn(3000));  // the last good setting stays
  CHECK(s.setPump(0, 0));             // back to continuous
  CHECK(s.pumpOn(30000));
}

int main() {
  std::printf("Safety rules (app/sketch/safety.h)\n");
  RUN(boots_with_water_off);
  RUN(reset_before_any_heartbeat_is_refused);
  RUN(heartbeats_alone_never_open_the_valve);
  RUN(heartbeat_plus_human_reset_opens_the_valve);
  RUN(silent_linux_closes_the_valve_after_the_timeout);
  RUN(regular_heartbeats_keep_it_running);
  RUN(alarm_closes_the_valve_and_sounds);
  RUN(alarm_is_latched_while_linux_runs);
  RUN(alarm_needs_a_reset_with_linux_alive);
  RUN(reset_with_stale_heartbeat_is_refused);
  RUN(alarm_then_linux_lost_becomes_failsafe);
  RUN(alarm_during_boot_failsafe_shows_as_alarm);
  RUN(alarm_with_stale_heartbeat_is_latched_and_shown_when_linux_returns);
  RUN(alarm_survives_a_linux_freeze);
  RUN(button_during_failsafe_keeps_the_alarm_latch);
  RUN(failsafe_without_alarm_does_not_become_alarm);
  RUN(alarm_after_reset_latches_again);
  RUN(no_bridge_call_reopens_after_an_alarm);
  RUN(linux_coming_back_does_not_reopen_by_itself);
  RUN(failsafe_buzzer_pulses);
  RUN(millis_wraparound_after_49_days);
  RUN(button_bounce_is_ignored);
  RUN(button_held_fires_once);
  RUN(button_debounce_timed_from_first_contact_even_at_zero);
  RUN(button_works_across_millis_wraparound);
  RUN(pump_runs_continuously_by_default);
  RUN(pump_pulses_when_set);
  RUN(pump_never_runs_in_failsafe);
  RUN(pump_stops_in_an_alarm);
  RUN(pump_quiet_time_counts_from_the_end_of_a_pulse);
  RUN(pump_quiet_time_is_zero_when_continuous);
  RUN(bad_pump_settings_are_refused);
  std::printf("\n%d checks, %d failed\n", checks, failures);
  return failures ? 1 : 0;
}
