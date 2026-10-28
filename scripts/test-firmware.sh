#!/usr/bin/env bash
# Test the microcontroller's safety rules (app/sketch/safety.h) on this computer.
# No board, no Arduino tools: just a C++ compiler.
#
#   scripts/test-firmware.sh
#
# Uses $CXX, else g++, else clang++. On Windows without either, Zig's compiler works:
#   pip install ziglang   then   CXX="python -m ziglang c++" scripts/test-firmware.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -z "${CXX:-}" ]; then
  if command -v g++ >/dev/null; then CXX=g++; elif command -v clang++ >/dev/null; then CXX=clang++; else
    echo "No C++ compiler found. Install g++ or clang++, or set CXX." >&2
    exit 1
  fi
fi

out="$(mktemp -d)/test_safety"
# shellcheck disable=SC2086  # CXX may be a command with arguments
$CXX -std=c++17 -Wall -Wextra -Werror -o "$out" app/tests/test_safety.cpp
"$out"
