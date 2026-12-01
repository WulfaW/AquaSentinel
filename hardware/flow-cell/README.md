# Flow cell

A 3D-printed frame closed by two glass microscope slides. Water enters at one end, passes a mesh, crosses the viewing chamber where the Daphnia live, passes a second mesh and leaves at the other end. The camera looks down through the top slide; the backlight shines up through the bottom slide.

![Flow cell sections, 4 mm depth](preview_d4.png)

Print and assembly guide for the lab team (Turkish): [docs/ekip/04-akis-hucresi.md](../../docs/ekip/04-akis-hucresi.md).

## Files

| File | |
|---|---|
| [`flow_cell.py`](flow_cell.py) | Parametric model. Edit the `Params` defaults or pass `--depth` |
| [`stl/flow_cell_d4.stl`](stl/flow_cell_d4.stl) | **Print this one first**: 4 mm water depth |
| [`stl/flow_cell_d3.5.stl`](stl/flow_cell_d3.5.stl), [`stl/flow_cell_d5.stl`](stl/flow_cell_d5.stl) | Shallower and deeper variants, for comparing how well the animals stay in focus |
| [`cad/akis_hucresi.blend`](cad/akis_hucresi.blend) | Blender scene of the cell, used for the renders below |
| [`renders/`](renders/) | Assembled and exploded renders for the documentation and video |

## v2: removable top slide (use this one)

The v1 cell above glues both slides, so the top slide can't come off to clean the cell, swap the mesh or move animals with a pipette. **v2** keeps everything else (same 40 × 15 chamber, mesh slots, barbs, flat glued bottom slide, no supports) and changes only the top:

- A **seal groove** (1.6 × 0.5 mm, room for a 0.8 mm silicone cord or a pre-cured bead) runs around the cavity and the mesh-slot ends in the pocket floor. Fill it with a bead of aquarium silicone and **let it cure fully before the glass touches it** (or press in a **0.8 mm** silicone cord: a 1 mm cord would be squeezed 50% when the slide bottoms out): the glass then seals against it without bonding. The slide still bottoms on the pocket floor, so the water depth and the mesh height don't change.
- A printed **clamp plate** with a window presses the slide down. It is held by **4 × M3 × 8 mm screws** into hex nut traps in four **ears** beside the frame (the frame itself has only a 3 mm rim, no room for screw bosses). The clamp is 3 mm thick on the 4 mm cell and 2 mm on the 5 mm cell, so the same M3 × 8 screw tip ends just above the bed and the cell sits flat.
- No screw ever touches the glass; the clamp rests on the frame's rim, so over-tightening can't crack the slide.
- Because the groove sits above the bores, the outlet bore is lower than in v1: z = 2.1 mm vs the inlet's 2.0 mm on the 4 mm cell (almost level), 3.1 mm on the 5 mm cell. **Bubbles:** fill the cell with the outlet end held up, and prefer the 5 mm cell if bubbles linger.
- The 3.5 mm depth is dropped in v2 (the groove would leave too little plastic over the inlet bore).

| File (`stl/v2/`) | |
|---|---|
| `flow_cell_v2_d4.stl`, `flow_cell_v2_d5.stl` | The cell, 4 mm and 5 mm water depth |
| `clamp_d4.stl`, `clamp_d5.stl` | Clamp plate for the matching cell (print window-up, 4 perimeters, 100% infill) |
| `coupon_frame_fit.stl` | **Print first (20 min):** frame with pocket, groove and ears only, no bores. Check that a real slide drops in, the groove is open, and the clamp and M3 screws line up. Its ears have only a shallow nut recess (the coupon is thinner than a nut), so they check hole alignment only; the nut is tested on `coupon_ear`. (Fixed 1 Dec: the trap went through the ear and left no screw hole.) |
| `coupon_ear.stl` | One ear (5 min): does an M3 nut fit the hex trap, does the screw thread in? |
| `coupon_mesh_slot.stl` | Can the printer make the 0.8 mm slot, as deep as the chamber? Does a strip of mesh fit? (Fixed 30 Nov: the first version had no floor and printed as two loose halves.) |
| `coupon_barb.stl` | A hose barb with bore: does 3 mm silicone tube push on and grip? |

**Measure your slides first.** The pocket is 75.4 × 25.4 mm for 75 × 25 slides; many slides sold in Turkey are **76 × 26 mm** and won't go in. For those, print the set in [`stl/v2/slide_76x26/`](stl/v2/slide_76x26/) (cell, clamp and `coupon_frame_fit`; the other coupons don't change). Any other size: `python hardware/flow-cell/flow_cell.py --slide 76x26` (length x width, mm).

**Independent audit:** [`audit_v2.py`](audit_v2.py) re-reads the exported STLs layer by layer and reports floating islands, plastic thickness over the bores, slide fit and seal squeeze; findings and fallbacks for failed coupons are in [`docs/mekanik-denetim.md`](../../docs/mekanik-denetim.md) (Turkish). The camera holder that carries this cell is in [`../camera-holder/`](../camera-holder/).

Preview sections: [`preview_v2_d4.png`](preview_v2_d4.png), [`preview_v2_d5.png`](preview_v2_d5.png). Regenerate: `python hardware/flow-cell/flow_cell.py --preview` (add `--v1` for the old glued cell).

**Not yet checked on a printer or with real glass:** the 0.4 mm slide clearance, the 0.5 mm groove depth vs the bead height, whether a 2 mm clamp is stiff enough over the 19 mm window (if it flexes, use the 3 mm clamp with an M3 × 10 screw and a 1 mm rubber foot under each ear), and whether the seal holds. The coupons exist to find that out cheaply. Also unproven: the horizontal hose barbs print in mid-air above the bed (the outlet barb is 1.6 mm up on the 5 mm cell); `coupon_barb` is the worst case, and if it sags print it with a thin support under the barb or use ready-made hose connectors. A second Codex pass computed on the final STLs (all 8 are one watertight piece; groove never breaks into a bore; nut traps open to the bed; clamp holes match the ears within 0.001 mm) and also noted: the barb stem wall is only 0.7 mm (3.0 mm stem, 1.6 mm bore) and its ridges start as floating islands 0.2–1.3 mm above the bed, so the barbs are the likeliest thing to fail on a printer; `coupon_barb` is the first test. Review notes from Codex and from a ChatGPT check of the STLs (30 Nov; it confirmed all 8 files watertight and the pocket, groove, hole and nut-trap sizes, found the loose mesh coupon, and flagged the cord squeeze): the 0.6 mm roof over the outlet bore is marginal for a watertight print, and a seated 1.2 mm slide stands 0.1 mm proud of the clamp plane (glass thicker than 1.1 mm loads the clamp first) — measure the slides you have.

Regenerate (and re-run the geometry checks):

```bash
pip install manifold3d trimesh matplotlib
```

```bash
python hardware/flow-cell/flow_cell.py --preview
```

Every build checks that the mesh is a closed solid, that the bores, plenums, chamber, mesh slots and slide pocket are open, and that the walls around them are solid. Parameter combinations that can't be printed (glue lands under 3 mm, less than 0.6 mm of plastic between a bore and the glass pocket, barbs sticking out of the frame) are rejected with a message.

## Key dimensions (4 mm version)

| | |
|---|---|
| Frame | 81.4 × 31.4 × 5.1 mm (101.4 mm long with barbs) |
| Viewing chamber | 40 × 15 × 4 mm |
| Water volume | ≈ 3.0 ml including plenums |
| Glass | 2 standard slides, 75 × 25 × 1–1.2 mm |
| Glue lands | 5 mm along the sides, ≥ 12 mm at the ends |
| Mesh strips | 2 × (17.7 × 4.0 mm), ~200 µm opening |
| Hose barbs | 3.0 mm stem with 3.6 mm ridges, for 3 mm ID silicone tubing; 1.6 mm bore |
| Inlet / outlet height | 2.0 mm / 2.6 mm above the bottom glass (outlet higher to carry bubbles out) |
| Plastic | ≈ 10 g PETG / 11 g PLA |

## Design choices

- **Bottom glass glued flat, top glass in a pocket.** A pocket on the bottom face would need a 75 × 25 mm bridge while printing. With the bottom face flat on the bed, the cell prints with **no supports and no bridges**, and the bottom slide is glued straight onto the smooth first-layer surface.
- **Mesh in slots, not glued over the bores.** The strips drop into slots from the top before the top slide goes on, so the glass holds them in place. The slots reach 1.5 mm into the side walls, so animals can't slip around the edges.
- **Plenums before the mesh** spread the inlet jet across the chamber's full width, so the animals don't get a strong current at one point.
- **Shallow chamber.** At 4 mm the animals stay close to the camera's focal plane and can't stack on top of each other; the 3.5 and 5 mm versions let the team check that trade-off in practice. Below 3.5 mm the barbs no longer fit within the frame thickness.

## Print settings

The samples and the first cell are printed in **natural / plain PLA** (no PETG on hand); PETG remains the target material. Same settings for both, except: PLA at the upper end of its temperature range (e.g. 210–215 °C) with the fan off for the first 3 layers, bed 60 °C; never clean a PLA cell in hot water (it softens at ~55–60 °C); PLA can creep under the clamp, so re-check the screws after the 48 h test. Scuff glue surfaces with 400 grit and wipe with isopropanol (silicone grips smooth plastic poorly).

| Setting | Value |
|---|---|
| Orientation | As exported: flat bottom face on the bed, pocket facing up |
| Layer height | 0.2 mm |
| Walls / perimeters | 4 |
| Infill | 100% (the part is small; solid walls don't leak) |
| Supports | None |
| Bed surface | Smooth (glass or smooth PEI): the bottom face is a glue surface |
| Ironing | Optional, on top surfaces: flatter glue lands for the top slide |

After printing, push a 1.5 mm drill bit or needle through both bores by hand to clear any strings.

## Open questions

- **Flow rate.** The pump gives up to ~80 ml/min, which would replace the whole cell volume in about 2 seconds and is far too strong for the animals. So the pump runs in short pulses, set in the board's `config.json` (`"pump_on_s": 1, "pump_period_s": 60` = 1 s every minute; 3 s would push about 4 mL, more than the whole cell). The microcontroller enforces them and never runs the pump in fail-safe. The right values are measured in the first wet tests ([guide 06](../../docs/ekip/06-temel-olcumler.md)).
- **Holder.** Designed (not printed): [`../camera-holder/`](../camera-holder/) fixes the cell over the backlight and the camera at 22–155 mm; the camera-specific adapter waits for the camera choice (#51).
- **Material safety.** Printed PETG and cured silicone must pass the 48 h Daphnia soak test before real measurements (see the [hardware notes](../README.md#flow-cell-design-notes)).
