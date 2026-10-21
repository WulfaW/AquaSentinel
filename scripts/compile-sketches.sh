#!/usr/bin/env bash
# Compile both MCU sketches for the Arduino UNO Q. No board needed.
#
#   scripts/compile-sketches.sh
#
# Needs arduino-cli on PATH (https://arduino.github.io/arduino-cli/). The first
# run downloads the UNO Q board package (several hundred MB).
#
# Windows: the toolchain breaks on paths over 260 characters ("collect2: cannot
# find 'ld'"). Keep the Arduino data folder short, for example:
#   export ARDUINO_DIRECTORIES_DATA=C:/arduino-data
set -euo pipefail
cd "$(dirname "$0")/.."

FQBN=arduino:zephyr:unoq
CORE=arduino:zephyr@1.0.0
LIBS=(Arduino_RouterBridge@0.4.4 OneWire@2.3.8)
SKETCHES=(app/sketch hardware/wiring/test-app/sketch)

arduino-cli core update-index
arduino-cli core install "$CORE"
arduino-cli lib install "${LIBS[@]}"

for sketch in "${SKETCHES[@]}"; do
  echo "== $sketch"
  arduino-cli compile --fqbn "$FQBN" --warnings all "$sketch"
done
echo "All sketches compiled."
