# Electronics enclosure

A printable two-part box (base + lid) that keeps the UNO Q, the breadboard, the two MOSFET modules and the 12 V jack together and away from the water.

![Enclosure preview](preview.png)

| File | |
|---|---|
| [`enclosure.py`](enclosure.py) | Parametric model: every size and position is in the `Params` dataclass |
| [`stl/enclosure_base.stl`](stl/enclosure_base.stl) | Base, open side up |
| [`stl/enclosure_lid.stl`](stl/enclosure_lid.stl) | Lid, already flipped: top surface on the bed |

Regenerate (and re-run the checks):

```bash
python hardware/enclosure/enclosure.py --preview
```

## Design

| Feature | Why |
|---|---|
| UNO Q on four 8 mm standoffs, standard UNO hole pattern | Clears the ~5 mm connectors under the board. Positions from Arduino's [mechanical drawing](https://github.com/arduino/docs-content/blob/main/content/hardware/uno/boards/uno-q/datasheet/assets/mechanical_drawing_unoq.svg). |
| **USB-C cut-out** in the left wall, 14 × 8 mm | Lined up with the board's USB-C, so the camera's OTG adapter plugs in from outside |
| Bays with L-shaped locating rails | Breadboard (83.5 × 54.5 mm) and two MOSFET modules (up to 42 × 21 mm), held with double-sided tape |
| **Cable holes low in the back wall** (1 × Ø10 for 12 V, 3 × Ø6.5 for pump, valve, temperature probe) | Outside cables hang in a drip loop below the holes, so water runs off before reaching them |
| **Vent slots high on the long walls, under the lid's skirt** | Air can flow (the UNO Q gets warm running vision), but drips from above hit the skirt |
| **Thin window (0.6 mm) over the LED matrix** | Print the lid in the **clear PETG** from the BOM and the matrix's OK / ALARM / FAIL shows through, with no opening for splashes |
| Ø16.2 mm hole | The 16 mm reset button (panel mount) |
| Ø5 mm hole | Access to the board's own power button (a long press restarts Linux) |
| 3 × 3 sound holes | Above the buzzer on the breadboard |
| Four corner pillars, M3 | Lid screws |

**Size:** base 174.8 × 98.8 × 40.4 mm; lid 180.4 × 104.4 mm. About 190 g of PETG in total. Fits a 220 × 220 mm bed.

This is **splash-resistant, not waterproof**: keep the box above and away from the flow cell and tubing.

## Print and assemble

| Setting | Value |
|---|---|
| Material | PETG. Base in any colour; **lid in clear PETG** for the LED window |
| Orientation | As exported, no supports needed |
| Layers / walls / infill | 0.2 mm · 3 walls · 20% |

1. Screw the UNO Q onto the standoffs with **4 × M3 × 6–8 mm** self-tapping screws (or M3 screws into the 2.6 mm holes).
2. Stick the breadboard and the MOSFET modules into their bays with double-sided tape.
3. Fit the reset button into the lid's 16 mm hole.
4. Thread the outside cables through the back-wall holes *before* connecting them to the screw terminals, and leave a drip loop outside.
5. Close the lid with **4 × M3 × 10 mm** screws into the corner pillars.

## Checks run on every build

- Base and lid are closed solids, and the lid doesn't collide with the base.
- These are open: the USB-C cut-out, all cable holes, the screw holes in the standoffs and pillars, the button, buzzer and power-access holes, and the pocket under the LED window.
- These are solid: the standoff walls, the floor under the standoffs, the pillars, the 0.6 mm LED window and the lid skirt.
- Parts must fit inside the box without overlapping each other or the pillars, there must be at least 20 mm above the board for jumper wires, and the USB-C cut-out must stay clear of the vent slots.

## Before printing

- **Hold the UNO Q against a paper print of the plan view** and check the USB-C and LED matrix positions. They come from the mechanical drawing but haven't been checked against a real board.
- Measure your MOSFET modules: if they're larger than 42 × 21 mm, change `mosfet_bays`.
