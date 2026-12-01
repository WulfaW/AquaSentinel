# Camera holder (design, not printed yet)

Holds the flow cell v2 over the backlight and a camera above it at a **repeatable, adjustable distance**. Tracks issue #57. Nothing here has been printed or tried with a real camera: treat every number as a design value until the checks at the bottom are done.

![Camera holder preview](preview.png)

| File | |
|---|---|
| [`camera_holder.py`](camera_holder.py) | Parametric model. Reads the cell's size from `../flow-cell/flow_cell.py`, so the two can't drift apart |
| `stl/holder_base.stl` | Base plate + stops + column with a mm scale, one piece, printed column up (130 × 105 × 192 mm) |
| `stl/holder_carriage.stl` | Sliding sleeve + arm + universal camera plate, printed as exported (arm on the bed) |
| `stl/slide_76x26/` | The same base for a cell regenerated for 76 × 26 mm slides |

```bash
python hardware/camera-holder/camera_holder.py --preview            # 75 x 25 slide cell
python hardware/camera-holder/camera_holder.py --slide 76x26        # cell printed for 76 x 26 slides
```

## How it works

- **Base** sits on the A5 LED tracing pad (BOM #22). A 54 × 21 mm window under the cell lets the light through the whole cavity (49.6 × 15 mm). The cell stands on its glued bottom slide; **six stops** (two per long side between the ears, one per end beside the barbs) put it back in the same place within 0.3 mm after every cleaning. Nothing clamps the cell to the base, so it lifts straight out with its tubes attached.
- **Column** (24 × 14 mm, three ribs at the foot) carries a **scale**: a long tick every 10 mm and a short one every 5 mm, numbered as the distance from the chamber's mid-depth (4 mm cell) to the **underside of the camera plate**. Read it at the carriage's bottom edge. On the 5 mm cell the mid-plane is 0.5 mm higher; subtract 0.5.
- **Carriage**: a sleeve with 0.3 mm clearance slides on the column. One **M3 × 8 screw** in the back wall (nut dropped into the slot from the top) pushes the column forward, so the sleeve's **front wall**, the one carrying the arm, is pressed flat against the column over its full 30 mm height. That face contact, not the clearance, sets the camera's tilt, so the camera comes back level every time.
- **Camera plate**: 54 × 44 × 6 mm with a Ø 22 mm window centred on the chamber and an M3 hole grid at 10 mm pitch. A camera-specific adapter (or zip ties / double-sided tape for a first test) mounts on it. **The adapter is deliberately not designed yet**: the camera (#51) isn't chosen, and the ESP32-CAM board has no mounting holes and solder joints near its edges, so the adapter needs a real board to measure.
- **Range**: plate 22–155 mm above the chamber mid-plane (the brief asks for 50–150 mm). The build fails if a parameter change loses that range.

Hardware: 1 × M3 × 8 + 1 × M3 nut (same as the cell clamp). About 140 cm³ of plastic (≈175 g PLA).

## Checks run on every build

Both parts are closed single solids that start on the bed and fit a 220 × 220 × 250 mm printer; the cell, its bottom glass and its clamp (built from `flow_cell.py`) don't touch the base; the stops are within 0.35 mm of the frame and their tops stay ≥ 0.5 mm below the clamp even on a 1.0 mm bottom slide (1.1 mm on the 4 mm cell since 1 Dec: `stop_h` 5 → 4 mm, the clamp could land on the stops); the light window is open under the whole cavity; the carriage at its lowest and highest positions touches neither the base nor the cell and keeps its window on the optical axis; the sleeve is bigger than the column.

## Choosing the distance (optics)

The holder doesn't pick the distance; the camera's lens does. Field width needed: chamber 40 mm + 4 mm margin each side = **48 mm**. For a lens with horizontal field of view *HFOV*, the lens-to-chamber distance that just frames it is `D = 48 / (2·tan(HFOV/2))`:

| HFOV | 40° | 50° | 60° | 70° |
|---|---|---|---|---|
| D for a 48 mm wide field | 66 mm | 51 mm | 42 mm | 34 mm |

The lens can only sit that close if it **focuses** that close. Small fixed-focus camera modules usually need their lens turned to focus near; phone and tablet cameras often can't focus closer than about 8–12 cm (the project's notes give 8–12 cm for the planned camera). In that case mount the camera at its closest sharp distance and accept a wider field: the chamber then covers less of the image, and the pixels per mm drop.

**Why not as close as possible?** The camera is not telecentric: animals at the bottom of the water look smaller than at the top. Water makes 4 mm of depth look like 3.0 mm (5 mm → 3.8 mm). Top-to-bottom scale difference:

| Distance D | 50 mm | 100 mm | 150 mm |
|---|---|---|---|
| 4 mm cell | 6 % | 3 % | 2 % |
| 5 mm cell | 8 % | 4 % | 2.5 % |

That error goes straight into the speed metric (mm/s) for an animal that changes depth. Longer distances shrink it; the shallow chamber is what keeps it small. Calibrate mm/px (#53) **at the chamber's mid-depth**.

## Calibration (after printing, once per camera height)

1. **Scale (mm/px):** the chamber itself is the ruler: 40.0 × 15.0 mm (printed to about ±0.2 mm, so ±0.5 % on the 40 mm length). Measure its length in pixels on a still frame: `mm_per_px = 40.0 / pixels`. A strip of mm graph paper laid on the bottom glass inside the cell checks it.
2. **Level:** compare the chamber's two long edges (and the two short ones) in pixels. More than 1 % difference means the camera is tilted: re-seat it on the plate, check the carriage screw is tight.
3. **Write down** the scale reading, the camera, the resolution and `mm_per_px` together (issue #53). After every move of the carriage, redo step 1.
4. **Pixel budget check (for the detector team):** the detector's blob-area limits (20–600 px at 960 × 540) were set for the earlier, wider tablet view. With a 48 mm wide field at 960 px (0.05 mm/px) an adult *D. magna* body (~3 × 2 mm) is roughly 60 × 40 px, well above 600 px². Check the limits against the real `mm_per_px` before the baseline run.

## Rigidity (estimate, not measured)

Column bending under a 1 N sideways push at the top: about 0.1 mm (PLA E ≈ 3.5 GPa, 24 × 14 mm section, 190 mm long). A small camera board weighs 10–20 g, so self-weight sag is negligible; the risk is a knock or the pump's vibration. **Don't put the pump on the same table without a soft pad**, and check in the video that the chamber edges don't move when the pump pulses.

## Light cabinet

Room light changing from day to night changes what the camera sees and can make the animals move to one side (see guide 06, step 2b). Cover the whole holder with a box (cardboard is fine) painted or lined **matte black** inside, with a slot for the tubes and the camera cable. The backlight is then the only light.

## Before printing / physical checks

- [ ] Print the cell first and check it passed its coupons; the base's stops are sized from the model, so **measure the printed cell** (frame 81.4 × 31.4 mm for 75 × 25 slides) and print the base only if it's within ±0.3 mm.
- [ ] Column prints 188 mm tall: check your printer's Z height and use a brim.
- [ ] The cell drops in and lifts out between the stops without force; the tubes clear the end stops.
- [ ] The carriage slides with no visible wobble before the screw is tightened; after tightening it doesn't slip under a light push.
- [ ] With the camera mounted: steps 1–2 of the calibration, and the chamber stays still in the video while the pump pulses.
- [ ] Backlight temperature: log the DS18B20 next to the cell for an hour with the pad on (it must not warm the water).
