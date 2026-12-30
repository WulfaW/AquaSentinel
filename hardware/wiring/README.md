# Wiring

Wiring for the pump, buzzer and reset button with the [purchased parts](../bom.md). **The connection table below is the design reference.** The KiCad schematic in [`kicad/`](kicad/) includes unused branches (see [below](#kicad-schematic)).

> **30 Dec 2026 build:** The UNO Q app runs. The D7 buzzer (BC337) beeps in FAILSAFE and Telegram alerts reach the group. The D4 button is wired, pending a full-system test. The pump is unwired pending a 12 V supply. Use the **one LR7843 for D6 (module #2)**. Skip the valve and probe branches in the drawings (rows 4, 5, 8 and 16–18). D5 is the reserved valve output. No valve, DS18B20 or 4.7 kΩ resistor was bought. ALARM and FAILSAFE command the pump to stop. Whether water still passes through the stopped pump is untested.

Step-by-step instructions for the lab team (Turkish): breadboard component test in [docs/ekip/03-kablolama.md](../../docs/ekip/03-kablolama.md), permanent build with pictures and pre-power checks in [docs/ekip/09-elektronik-montaj.md](../../docs/ekip/09-elektronik-montaj.md). The pictures are drawn by [`images/assembly_figures.py`](images/assembly_figures.py).

![Wiring schematic](kicad/aquasentinel.png)

[PDF](kicad/aquasentinel.pdf) · [KiCad project](kicad/aquasentinel.kicad_pro)

> **Schematic v2 (1 Dec)** adds the 3 A fuse (F1), the main switch on the actuator branch (SW2, net `+12V_SW`), the 1000 µF capacitor (C1), the two 100 nF capacitors (C2, C3), the buzzer base pull-down (R5) and draws 1N4007 instead of 1N5819. The drawing is checked against the original two-module table by the tests and by KiCad's ERC in CI (0 errors, 0 warnings on PR #65). **The PNG and PDF below are still the v1 export:** the v2 PDF is the `schematic` artifact of the CI run; refresh the files in the repo with `python hardware/wiring/kicad/generate.py --export` on a computer with KiCad. For the pump circuit, see [what still needs a physical test](#physical-checks-still-open).

## Pin map

| UNO Q pin | Net | Connects to | Notes |
|---|---|---|---|
| VIN | +12V | DC jack + | Board power, 7–24 V input |
| GND | GND | DC jack −, all module and sensor grounds | One common ground |
| 5V | +5V | Buzzer + | Board's 5 V rail (also live when powered from VIN) |
| 3.3V | +3.3V | Unused | No probe pull-up |
| D2 | TEMP | Unconnected | Temperature probe omitted |
| D4 | BTN | Reset button → GND | Internal pull-up; pressed = LOW |
| D5 | VALVE | Unconnected | Reserved firmware output |
| D6 | PUMP | MOSFET module #2 `IN` input, 10 kΩ to GND | HIGH = pump on |
| D7 | BUZZ | 1 kΩ → NPN base | HIGH = buzzer on |

Avoid **D0/D1** (UART, `USART1`). From the [UNO Q datasheet](https://docs.arduino.cc/resources/datasheets/ABX00162-ABX00173-datasheet.pdf) (section 9): the header pins are **3.3 V logic**; most are 5 V-tolerant *as inputs*, but **D3 is not** (never put 5 V on D3, A0 or A1). The datasheet gives **no per-pin current limit**, so we keep every pin far below what an STM32 pin can do: the heaviest is D7 at ≈ 2.6 mA (buzzer transistor base); D6 drives a module's optocoupler input (a few mA through its on-board resistor, not measured) and a 10 kΩ pull-down (0.33 mA). The datasheet marks D3, D5, D6, D9, D10, D11 as PWM-capable; **we don't use PWM** (the pump is pulsed on/off for seconds by `safety.h`).

## Connections

Module #2 is the only driver. The numbering follows the schematic. Rows marked **omit** are unused.

| # | From | To | Wire |
|---|---|---|---|
| 1 | DC jack + | **3 A fuse**, then UNO Q VIN (always powered) | signal-gauge jumper is fine |
| 2 | Fuse output | **Main switch** → Module #2 power + (net `+12V_SW`) | ≥ 0.5 mm² (≈ 20 AWG). The switch is on the actuator branch only: it cuts the pump by hand, while Linux keeps running and is never power-cut (shut it down with `sudo poweroff` before unplugging) |
| 3 | DC jack − | **Star ground**: one terminal block that the jack −, UNO Q GND, module #2 power − and C1 − each reach with their own wire | ≥ 0.5 mm² (the board's GND wire can be thinner) |
| 4 | Module #1 | **Omit** valve coil | Unused |
| 5 | Module #1 | Omit diode and capacitor | Unused |
| 6 | Module #2 load + / load − | Pump motor (+ to load +, sets the flow direction) | ≥ 0.5 mm² |
| 7 | Module #2 load + / load − | 1N4007: **stripe to load +**; plus a 100 nF capacitor across the same two terminals (pump motor noise) | |
| 8 | UNO Q D5 | Leave unconnected | Reserved |
| 9 | UNO Q D6 | Module #2 signal input; 10 kΩ from D6 to GND | |
| 10 | UNO Q GND | Module #2 signal GND | |
| 11 | UNO Q 5V | Buzzer + | |
| 12 | Buzzer − | NPN collector | |
| 13 | NPN emitter | GND | |
| 14 | UNO Q D7 | 1 kΩ → NPN base; 10 kΩ from the base to GND | keeps the buzzer silent while the MCU boots |
| 15 | UNO Q D4 | Button, other leg to GND | |
| 16 | Omit | No temperature probe | — |
| 17 | UNO Q D2 | Leave unconnected | No pull-up |
| 18 | Omit | No probe ground | — |
| 19 | Main switch output (`+12V_SW`) / star ground | 1000 µF 25 V capacitor C1: **long leg (+) to `+12V_SW`, striped side (−) to GND**, right at the module's power terminals | ≥ 0.5 mm² |

**Module: LR7843 board, [Robotistan](https://www.robotistan.com/lr7843-mosfet-kontrol-modulu), chosen 16 Dec because the D4184 module went out of stock.** The table above keeps the generic names; on this board they are:

| Name in the table | On the LR7843 board |
|---|---|
| power + **and** load + | one terminal, `+` (also written `V+`): the supply wire, the load +, the diode stripe and the capacitor all meet there |
| load − | `LOAD` |
| power − | `−` (or `GND`) on the power side |
| signal input / signal GND | `IN` (printed `PWM` on some boards) / `GND` on the signal side |

Read the print on your board before wiring; don't go by position. The screw terminals and the pin header come loose in the bag and **have to be soldered on**. The signal side is optically isolated from the power side, so the signal GND wire (row 10) is required. Up to four wires meet at `+`: join them outside (terminal block or perfboard) and take one wire into the screw. A D4184 module also works if it is back in stock: its load + is tied to its supply +, and load − is the switched side.

## Design notes

- **Power budget (unmeasured).** Use a 12 V ≥ 2 A centre-positive adapter (5.5×2.1 mm). The ESP32-CAM uses its own 5 V 2 A supply. Measure pump startup current and supply dip before relying on the adapter ([checks](#physical-checks-still-open)).
- **Fuse.** The 3 A fast glass fuse protects the wiring against a short (a reversed flyback diode, a pinched wire), not the loads. It sits on the + side right after the jack, before anything else, so a short anywhere downstream blows it.
- **Reverse polarity.** The datasheet says the board's DC input was *tested* with −24 V but that "operation is specified only with the correct polarity"; our modules, capacitor and buzzer have no protection at all. So: measure the adapter's plug with a multimeter (centre = +) before the first connection, and never swap adapters without measuring again. No extra part needed.
- **Switching at 3.3 V.** The LR7843 board drives its MOSFET through an optocoupler, with the gate fed from the 12 V side, so the MOSFET does not depend on the 3.3 V level; the pin only has to light the optocoupler. The listing says 3.3–5 V trigger and gives no input current: **not tested on the UNO Q**. Physical check: with the pump running, the voltage between `+` and `LOAD` must be close to 12 V and the module must stay cool ([checks](#physical-checks-still-open)). Before connecting a load, confirm with the [test app](test-app/) that the output turns on when the pin is HIGH and stays off at boot.
- **Star ground.** Pump current must return to the jack through the thick wires, not through the UNO Q's GND pin and the thin signal jumpers. With every GND meeting at one terminal (row 3), the only shared piece of wire is that terminal. On the LR7843 board the signal side is behind an optocoupler, so its signal GND (row 10) is the only return path for the input: it must be wired. Check with the continuity beeper whether your board also ties it to the power `−`; either way, wire both.
- **Motor noise.** The pump's brushed motor sparks; the 100 nF right at its terminals (row 7) and the 1000 µF at the module's input (row 19) keep it off the 12 V rail; the board's VIN gets its own wire from the fuse. Keep the signal jumpers away from the pump wires, and twist the pump pair.
- **Main switch lamp.** The KCD4 is a lit rocker. The product page gives neither the lamp voltage nor the pin layout, and many of these lamps are 230 V neons that won't light on 12 V. Wire only the two switching pins (check with the continuity beeper which two close when ON); if a third pin exists it is the lamp's return and can go to GND **only** if the lamp is confirmed to be 12 V. An unlit lamp is harmless.

- **Pump off at boot.** A 10 kΩ pull-down on D6 is meant to keep the MOSFET off while the MCU resets. Verify this before connecting the pump.
- **Flyback diode.** The 1N4007 across the pump motor clamps the turn-off spike. Reversing it shorts the supply when the MOSFET turns on. The pump is switched on/off without PWM.
- **Buzzer via transistor.** The 5 V buzzer uses a transistor driver. The BC337 switches it from the 5 V rail; with a 1 kΩ base resistor, base current is about 2.6 mA.
- **Supply dip.** A DC pump draws a short surge when it starts, which can pull the 12 V rail down. The board sits before the main switch and has its own buck converter (7–24 V input, datasheet section 3), so a dip to about 10 V should not reset it; the 1000 µF capacitor at the module (row 19) smooths what's left. The sketch switches the pump fully on and off (no PWM, no soft start). If the UNO Q still resets at pump start, add a bigger capacitor first; a PWM ramp would need firmware changes (MCU work, not wiring).
- **12 V wiring stays off the breadboard.** Pump currents go through the screw terminals and heavier wire; the breadboard carries only 3.3 V and 5 V signals.

## Physical checks still open

The pump circuit still needs these checks. Skip E9 (no probe). Results go into issue [#11](https://github.com/WulfaW/AquaSentinel/issues/11). The [team guide](../../docs/ekip/09-elektronik-montaj.md) has the recording form.

| # | Check | Pass | Why |
|---|---|---|---|
| E1 | Adapter plug polarity and open-circuit voltage | centre +, 11.5–12.8 V | no reverse-polarity protection on the 12 V branch |
| E2 | Continuity, power off: jack + to GND, `+12V_SW` to GND | no beep (not shorted) | catches a reversed diode or capacitor before power |
| E3 | Main switch OFF: module's DC+ at 0 V, board still on | 0 V / board LEDs on | the switch cuts only the pump (row 2) |
| E4 | Board booting with the pump module connected (main switch ON) | pump stays off; with the main app the buzzer beeps on/off and the matrix shows FAIL (boot state FAILSAFE, expected); with the test app everything stays off | 10 kΩ pull-down while the MCU resets, firmware boots in FAILSAFE |
| E5 | Pump running: voltage across OUT+/OUT− of module #2 | ≥ 11 V (≤ 1 V lost in the MOSFET) | 3.3 V gate drive is not guaranteed by the datasheet |
| E6 | Pump current (multimeter in series, 10 A socket), steady and at start | write both down | the 0.42 A figure is the seller's, not measured |
| E7 | Module temperature after 30 min pump on | touchable (< 50 °C) | same as E5 |
| E8 | 12 V rail at the module while the pump starts (min/max mode if the meter has it) | stays above 10 V, UNO Q doesn't reset | supply dip |
| E9 | Temperature probe omitted | skip | No DS18B20 fitted |
| E10 | Fuse is a 3 A part, in the **+** line, right after the jack (look, don't short-test it) | visual | a short anywhere downstream must blow it |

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
