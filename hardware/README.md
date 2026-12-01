# Hardware

| Path | Contents |
|---|---|
| [`bom.md`](bom.md) | Bill of materials |
| [`flow-cell/`](flow-cell/) | Parametric flow cell model (Python) and printable STL files |
| [`camera-holder/`](camera-holder/) | Parametric camera holder for the flow cell (base with cell stops and light window, column with mm scale, sliding camera carriage); design only, not printed yet |
| [`parts/`](parts/) | Parametric pump cradle + pad seat, modular valve base, tube clips, container/probe holders, ESP32-CAM adapter, tablet shelf legs, LED corners, diffuser, light cabinet joints, scale target, alternative cell for M5 fittings; interface data for the device layout (`interfaces.json`); design only, not printed yet |
| [`enclosure/`](enclosure/) | Parametric electronics enclosure v2 (Python) and printable STL files (base, lid, brand plate, feet) |
| [`assembly/`](assembly/) | Integrated device: full assembly (GLB), integration checks, renders, technical drawings (Turkish README) |
| [`production/`](production/) | Production and assembly package for the lab team (Turkish): print table, parts list, drawings, assembly guide, coupon fixes, filament/cost |
| [`wiring/`](wiring/) | Pin map, connection table, KiCad schematic (with PDF), component test app |

## Flow cell design notes

- **Frame printed, window not.** FDM prints aren't optically clear. Print a PETG frame and glue glass microscope slides into it as the top and bottom windows.
- **Depth.** Keep the chamber shallow (around 3–5 mm for adults) so the animals stay in the camera's focal plane and don't stack on top of each other.
- **Containment.** Mesh (~200 µm) across the inlet and outlet keeps Daphnia in the cell while water flows through.
- **Materials can be toxic.** Some filaments, resins and uncured silicones leach chemicals that harm Daphnia, which would fake a "pollution" signal. Before real tests: soak printed and sealed parts in culture water for 48 h, then check Daphnia survival and behaviour in that water against a control.
- **No bubbles.** Bubbles look like animals to the tracker. Fill the cell slowly, design the outlet at the top, and avoid sharp corners in the channel.
- **Light.** The backlight sits under the cell and the camera above it, and the whole optical path is enclosed so room lighting doesn't change between day and night.

## Electrical safety

- 12 V (pump, valve) and the board's logic are separate circuits joined only through the MOSFET modules and a common ground.
- Electronics go in their own enclosure, above and away from any water; use drip loops on the cables.
- Use the wiring guide's checklist before powering on for the first time.
