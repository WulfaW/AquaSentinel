# Electronics enclosure v2

A printed box (base + lid + brand plate + 4 feet) for the **final soldered build** of BOM v3 / wiring v2: UNO Q, three MOSFET modules (LR7843, 33 × 16 mm; valve, pump, spare), the 4×6 cm signal perfboard, the 5×5 cm power perfboard (fuse, terminal blocks, 1000 µF, star ground), the KCD4 main switch, the 12 V barrel jack, the reset button and the buzzer. **Design only: nothing has been printed or test-fitted.** Where it sits in the device: [`../assembly/`](../assembly/README.md).

![Enclosure v2](preview.png)

Technical drawing with dimensions and mounting points: [`../assembly/drawings/enclosure_v2_drawing.png`](../assembly/drawings/enclosure_v2_drawing.png). Rendered: [`../assembly/renders/enclosure_detail.png`](../assembly/renders/enclosure_detail.png), [`enclosure_exploded.png`](../assembly/renders/enclosure_exploded.png).

| File | Qty | |
|---|---|---|
| [`enclosure.py`](enclosure.py) | | Parametric model; every size and position is in `Params` |
| `stl/enclosure_base.stl` | 1 | Base, floor on the bed (204.8 × 138.8 × 44.4 mm incl. ears) |
| `stl/enclosure_lid.stl` | 1 | Lid, top face on the bed (210.4 × 122.4 × 14.4 mm) — **clear PETG** |
| `stl/enclosure_brand_plate.stl` | 1 | 128 × 24 mm plate, raised lettering: change filament at 3.0 mm for two colours |
| `stl/enclosure_foot.stl` | 4 | 12 mm spacer under each ear |

```bash
python hardware/enclosure/enclosure.py --preview
```

## What changed from v1 and why

| v1 problem (checked against BOM v3 / wiring v2 / guide 09) | v2 |
|---|---|
| No room for the 3rd (spare) MOSFET module, fuse, terminal blocks, main switch (guide 09 step 7, issue #58) | 3 module bays, 50×50 power-perfboard bay, KCD4 cut-out in the front wall |
| Breadboard bay only | 4×6 cm signal perfboard bay (the permanent build); the breadboard stays outside for tests |
| 12 V jack loose behind a Ø10 hole | Cradle + zip-tie anchor behind an Ø8 hole: the plug goes in from outside, a pull on the cable doesn't reach the screw terminals |
| Cable holes: cables had to be unscrewed to remove the box | **Open-top notches** in the left wall (the side facing the tray), closed by **tongues on the lid**; each cable has a zip-tie anchor inside (strain relief). Lid off → lift the cable out |
| Only high vents | Floor slots under the UNO Q + high wall vents under the lid skirt; the box stands 12 mm up on feet → chimney airflow. Water from above lands on the lid/skirt |
| Free-standing | Four ears with M3 holes: bolted to the base plate through 12 mm feet, nut under the plate |
| No branding | Brand plate on 2 × M3 in the front wall; lettering ≥ 4.5 mm bold (strokes ≥ 0.5 mm) |
| Round lid pillars met the walls in thin slivers (validation finding) | Square corner blocks |
| Debossed lid labels 3–4 mm left 0.25 mm walls (validation finding) | 5 mm bold with 1 mm letter spacing |
| Base exported at z = −2.4 (validation finding) | All parts exported starting at z = 0 |

Splash-resistant, **not waterproof**: the box stands outside the spill tray, beside it and raised.

## Print

| Part | Material | Orientation | Layer / walls / infill | Supports | ≈ g (sliced estimate) |
|---|---|---|---|---|---|
| Base | PETG (any colour, dark looks best) | as exported, floor down | 0.2 mm · 3 · 20 % | none (notches, slots and holes are open or bridged ≤ 8 mm; the switch hole is 22 wide × 30 tall, rocker vertical, so its top edge is a 22 mm bridge, not 30 mm) | 96 |
| Lid | **clear PETG** | as exported, top down | 0.2 mm · 3 · 20 % | none (tongues stand up from the bed side) | 59 |
| Brand plate | PETG/PLA, 2 colours | flat | 0.2 mm · 3 · 100 % | none | 8 |
| Foot ×4 | PETG | upright | 0.2 mm · 3 · 100 % | none | 4 total |

≈ 167 g PETG for the box (≈ 125 TL at the BOM's 744 TL/kg). The gram figures are from volume and surface area with 3 walls / 20 %, not from a slicer: check in the slicer.

Hardware: 4 × M3 × 6–8 (UNO Q), 4 × M3 × 10 (lid), 2 × M3 × 8 + nuts (brand plate), 4 × M3 × 25 + nuts + washers (ears → feet → base plate), 4 zip ties ≤ 4 mm wide, double-sided foam tape (modules, perfboards).

## Measure before printing (the build lists these too)

| Size | Value in the model | Why it matters |
|---|---|---|
| MOSFET module outline | bay ≤ 42 × 21 mm | module must drop between the rails |
| KCD4 panel cut-out and body depth | 30 × 22 mm (fitted **vertically**: 22 wide × 30 tall), 28 mm | not on the product page; the rocker snaps into the cut-out |
| Barrel jack body Ø and length with terminals | 11 mm, 34 mm | cradle fit |
| Reset button depth under the panel incl. nut | 25 mm | must clear the parts under it |
| Cable diameters (pump, valve, DS18B20) | ≤ 6 mm | notch opening under the tongue is 7 × 6 mm |
| UNO Q USB-C and LED matrix positions | from Arduino's drawing | hold the board on a 1:1 paper print of the plan view |

Physical acceptance after printing: board screws into all 4 standoffs without forcing; lid closes with the cables in the notches and doesn't rock; switch snaps in and holds; jack plug goes in from outside with the jack held by the zip tie; LED matrix states readable through the lid window; box stands level on its feet.

## Checks run on every build

All four parts are closed, single connected solids and fit a 220 × 220 mm bed; lid and brand plate don't collide with the base; the parts' footprints don't overlap each other, the pillars, the switch body, the jack or (for tall parts) the reset button; ≥ 20 mm above the board for jumpers; the USB-C and switch cut-outs stay clear of the vents; the cable opening is below the skirt; and a list of points must be open (cut-outs, holes, tunnels, vents, notches) or solid (standoffs, pillars, LED window, skirt, tongues, cradle, ears). `vision/tests/test_enclosure_assembly.py` runs them in CI.
