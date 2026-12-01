# Wiring

Wiring for the pump, valve, temperature probe, buzzer and reset button with the [BOM v3](../bom.md) parts. **The connection table below is the source of truth.** The KiCad schematic in [`kicad/`](kicad/) is generated from the same nets (see [below](#kicad-schematic)); a test checks that the two agree.

Step-by-step build instructions for the lab team (Turkish): [docs/ekip/03-kablolama.md](../../docs/ekip/03-kablolama.md).

![Wiring schematic](kicad/aquasentinel.png)

[PDF](kicad/aquasentinel.pdf) · [KiCad project](kicad/aquasentinel.kicad_pro)

> **Schematic is behind the table (30 Nov).** The picture does not show yet the 3 A fuse, the main switch on the actuator branch, the two 100 nF capacitors across the pump and valve terminals, and the 10 kΩ pull-down on the buzzer transistor's base. It also draws 1N5819 where we now use 1N4007. **The connection table below is correct;** regenerate the schematic with KiCad installed (`generate.py --export`) after updating it.

## Pin map

| UNO Q pin | Net | Connects to | Notes |
|---|---|---|---|
| VIN | +12V | DC jack + | Board power, 7–24 V input |
| GND | GND | DC jack −, all module and sensor grounds | One common ground |
| 5V | +5V | Buzzer + | Board's 5 V rail (also live when powered from VIN) |
| 3.3V | +3.3V | DS18B20 VDD, 4.7 kΩ pull-up | |
| D2 | TEMP | DS18B20 DQ | D2 is the pin users report working for OneWire on the UNO Q |
| D4 | BTN | Reset button → GND | Internal pull-up; pressed = LOW |
| D5 | VALVE | D4184 module #1 signal input, 10 kΩ to GND | HIGH = valve open |
| D6 | PUMP | D4184 module #2 signal input, 10 kΩ to GND | HIGH = pump on |
| D7 | BUZZ | 1 kΩ → NPN base | HIGH = buzzer on |

Avoid **D0/D1** (UART). The MCU's GPIOs are 3.3 V logic, 20 mA per pin max.

## Connections

| # | From | To | Wire |
|---|---|---|---|
| 1 | DC jack + | **3 A fuse**, then UNO Q VIN (always powered) | signal-gauge jumper is fine |
| 2 | Fuse output | **Main switch** → Module #1 power + **and** module #2 power + | ≥ 0.5 mm² (≈ 20 AWG). The switch is on the actuator branch only: it cuts the pump and valve by hand, while Linux keeps running and is never power-cut (shut it down with `sudo poweroff` before unplugging) |
| 3 | DC jack − | UNO Q GND, module #1 power −, module #2 power − | ≥ 0.5 mm² |
| 4 | Module #1 load + / load − | Valve coil (either way round) | ≥ 0.5 mm² |
| 5 | Module #1 load + / load − | 1N4007: **stripe (cathode) to load +**, other end to load −; plus a 100 nF ceramic capacitor across the same two terminals | |
| 6 | Module #2 load + / load − | Pump motor (+ to load +, sets the flow direction) | ≥ 0.5 mm² |
| 7 | Module #2 load + / load − | 1N4007: **stripe to load +**; plus a 100 nF ceramic capacitor across the same two terminals (pump motor noise) | |
| 8 | UNO Q D5 | Module #1 signal input; 10 kΩ from D5 to GND | |
| 9 | UNO Q D6 | Module #2 signal input; 10 kΩ from D6 to GND | |
| 10 | UNO Q GND | Module #1 and #2 signal GND | |
| 11 | UNO Q 5V | Buzzer + | |
| 12 | Buzzer − | NPN collector | |
| 13 | NPN emitter | GND | |
| 14 | UNO Q D7 | 1 kΩ → NPN base; 10 kΩ from the base to GND | keeps the buzzer silent while the MCU boots |
| 15 | UNO Q D4 | Button, other leg to GND | |
| 16 | UNO Q 3.3V | DS18B20 VDD (red) | |
| 17 | UNO Q D2 | DS18B20 DQ (yellow); 4.7 kΩ between DQ and 3.3V | |
| 18 | UNO Q GND | DS18B20 GND (black) | |
| 19 | DC jack + / DC jack − | 1000 µF 25 V capacitor: **long leg (+) to jack +, striped side (−) to jack −**, right at the modules' power terminals | ≥ 0.5 mm² |

Terminal names differ between D4184 boards (e.g. `DC+ DC−` / `VIN+ VIN−` for power, `OUT+ OUT−` for the load, `PWM`/`TRIG` and `GND` for the signal). On these modules the load + terminal is tied to the supply +, and load − is the switched side.

## Design notes

- **Fail-closed at boot.** While the MCU is resetting, its pins float. The 10 kΩ pull-downs on D5 and D6 hold the MOSFETs off, so the normally-closed valve stays shut and the pump stays off. This backs up the firmware's `FAILSAFE` boot state.
- **Flyback diodes.** The valve coil and pump motor produce a voltage spike when switched off. The diode across each load clamps it; reversed, it would short the supply when the MOSFET turns on.
- **Buzzer via transistor.** The TMB12A05 needs 4–8 V and up to 30 mA, more than a 3.3 V GPIO can supply. The NPN switches it from the 5 V rail; with a 1 kΩ base resistor, base current is about 2.6 mA.
- **DS18B20 on the UNO Q is a known risk.** Early 2026 reports on the [Arduino forum](https://forum.arduino.cc/t/ds18b20-onewire-not-detected-on-arduino-uno-q-zephyr-timing-gpio-rpc-issue/1422785) describe the sensor not being detected because of a microsecond-timing problem in the Zephyr core. Later posts report it working after updates. Compiling confirms part of the cause: OneWire 2.3.8 has no fast pin access for this board and warns that it falls back to the standard `digitalRead`/`digitalWrite` calls, with "operation not guaranteed". The [test app](test-app/) checks the sensor first. Fallback: a waterproof 10 kΩ NTC thermistor on an analog pin (no timing requirements).
- **Supply dip.** A DC pump draws a short surge when it starts, which can pull the 12 V rail down far enough to reset the UNO Q. The 1000 µF capacitor across the rail (row 19) smooths it; the current sketch switches the pump fully on and off (no PWM soft start); if the UNO Q still resets at pump start, add a ramp in `sketch.ino` or a bigger capacitor.
- **12 V wiring stays off the breadboard.** Pump and valve currents go through the screw terminals and heavier wire; the breadboard carries only 3.3 V and 5 V signals.

## Component test

[`test-app/`](test-app/) is a separate App Lab app that checks each part on its own: temperature, button, buzzer, valve, pump. It's not the real application. It **compiles and links** for the UNO Q (`scripts/compile-sketches.sh`) but hasn't run on a board yet.

## KiCad schematic

[`kicad/`](kicad/) is a KiCad project (opens in KiCad 8, 9 and 10). It is generated by [`kicad/generate.py`](kicad/generate.py) from the same nets as the connection table above. Edit the script, not the schematic, then:

```bash
python hardware/wiring/kicad/generate.py --export
```

This writes the schematic, its symbol library and project files, then runs KiCad's electrical rules check (ERC) and stops on any error or warning. Finally it exports `aquasentinel.pdf`, `.svg` and `.png`. It needs KiCad installed; it finds `kicad-cli` on its own, or you can set `KICAD_CLI`. Without `--export`, it needs only Python.

Checks:
- `vision/tests/test_kicad_schematic.py` reads every connection back from the drawn wires and labels and compares them with the nets. It also checks the UNO Q pins against the pin map above, and that the pull-downs and flyback diodes are in place.
- KiCad ERC: 0 errors, 0 warnings. CI runs it too, in KiCad's Docker image.
