"""Independent audit of the committed flow cell v2 STL files (reads the STLs, not the model).

flow_cell.py checks its own model. This script measures the *exported* files layer by layer the way a
slicer would see them, and adds the numbers that depend on real hardware (slide size and thickness,
cord diameter), so a mistake in the generator can't hide behind its own checks.

    pip install manifold3d trimesh numpy
    python hardware/flow-cell/audit_v2.py            # report
    python hardware/flow-cell/audit_v2.py --strict   # exit 1 if a blocking problem is found

Everything here is geometry. Nothing in this report has been checked on a printer or with real glass.
"""

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

STL = Path(__file__).resolve().parent / "stl" / "v2"
LAYER = 0.2  # mm, the layer height in the print guide
FIRST = 0.2

# Nominal hardware (ISO / common market sizes). Measure the real parts: these are assumptions.
SLIDES = {  # length, width (mm); thickness range 1.0-1.2 is checked separately
    "75 x 25 (ISO 8037-1 eski / Avrupa)": (75.0, 25.0),
    "76 x 26 (Türkiye'de yaygın lam ölçüsü)": (76.0, 26.0),
    "76.2 x 25.4 (3 x 1 inç)": (76.2, 25.4),
}
M3_NUT_AF = 5.5  # ISO 4032 / DIN 934
M3_NUT_H = 2.4


def load(name: str) -> Manifold:
    tm = trimesh.load(STL / name, process=True)
    mesh = Mesh(vert_properties=np.asarray(tm.vertices, dtype=np.float32),
                tri_verts=np.asarray(tm.faces, dtype=np.uint32))
    m = Manifold(mesh)
    assert not m.is_empty(), f"{name}: not a valid manifold"
    return m


def layers(m: Manifold):
    """(z, CrossSection) at the middle of every printed layer."""
    top = m.bounding_box()[5]
    z = FIRST / 2
    while z < top:
        yield z, m.slice(z)
        z = z + (FIRST / 2 + LAYER / 2 if z == FIRST / 2 else LAYER)


def floating_islands(m: Manifold, min_area=0.05):
    """Pieces of a layer that touch nothing in the layer below: the slicer prints them in mid-air."""
    out = []
    prev = None
    for z, cs in layers(m):
        if prev is not None:
            for piece in cs.decompose():
                if piece.area() < min_area:
                    continue
                if (piece ^ prev).area() < 1e-4:
                    b = piece.bounds()
                    out.append((round(z, 2), round(piece.area(), 2), [round(v, 1) for v in b]))
        prev = cs
    return out


def overhang_area(m: Manifold):
    """Area per layer that sticks out more than 45 deg past the layer below (needs bridging or support)."""
    out = []
    prev = None
    for z, cs in layers(m):
        if prev is not None:
            hang = cs - prev.offset(LAYER)
            a = hang.area()
            if a > 0.5:
                out.append((round(z, 2), round(a, 1), [round(v, 1) for v in hang.bounds()]))
        prev = cs
    return out


def open_ring(m: Manifold, z, x, y):
    """Is (x, y) open (no plastic) at height z?"""
    probe = Manifold.cube([0.05, 0.05, 0.05], center=True).translate([x, y, z])
    return (m ^ probe).volume() == 0


def vertical_gap(m: Manifold, x, y, z_from, z_to, step=0.02):
    """Solid run along z at (x, y): list of (start, end) of plastic between z_from and z_to."""
    runs, start = [], None
    z = z_from
    while z <= z_to:
        solid = not open_ring(m, z, x, y)
        if solid and start is None:
            start = z
        if not solid and start is not None:
            runs.append((round(start, 2), round(z - step, 2)))
            start = None
        z += step
    if start is not None:
        runs.append((round(start, 2), round(z_to, 2)))
    return runs


def report(strict: bool) -> int:
    blocking = []
    print("# Flow cell v2: independent STL audit\n")
    print("Layer analysis at 0.2 mm layers (slice at mid-layer), from the committed STLs.\n")

    for name in ["flow_cell_v2_d4.stl", "flow_cell_v2_d5.stl", "coupon_barb.stl", "clamp_d4.stl",
                 "clamp_d5.stl", "coupon_frame_fit.stl", "coupon_ear.stl", "coupon_mesh_slot.stl"]:
        m = load(name)
        isl = floating_islands(m)
        print(f"## {name}  ({m.volume() / 1000:.2f} cm3, {len(m.decompose())} piece)")
        if isl:
            print(f"- FLOATING ISLANDS (printed in mid-air): {len(isl)} layer pieces, first at z = {isl[0][0]} mm")
            xs = sorted({round(b[0]) for _, _, b in isl})
            print(f"  x positions (mm): {xs[:8]}{' ...' if len(xs) > 8 else ''}")
        else:
            print("- no floating islands")
        hang = overhang_area(m)
        if hang:
            worst = max(hang, key=lambda h: h[1])
            print(f"- overhang > 45 deg on {len(hang)} layers; largest {worst[1]} mm2 at z = {worst[0]} "
                  f"(x {worst[2][0]}..{worst[2][2]}, y {worst[2][1]}..{worst[2][3]})")
        print()

    # Plastic thickness at the critical spots, measured on the STL
    print("## Measured plastic thickness (vertical, on the STL)\n")
    for d, name in ((4, "flow_cell_v2_d4.stl"), (5, "flow_cell_v2_d5.stl")):
        m = load(name)
        top = m.bounding_box()[5]
        floor = d  # pocket floor = chamber depth
        # outlet bore under the seal groove (x = 26.6 is the groove centre line) and under the pocket floor
        for label, x in (("outlet bore -> seal groove", 26.6), ("outlet bore -> pocket floor", 33.0),
                         ("inlet bore -> seal groove", -26.6), ("inlet bore -> pocket floor", -33.0)):
            runs = vertical_gap(m, x, 0.0, 0.0, top)
            # the run that ends at a free surface above the bore
            above = [r for r in runs if r[0] > 1.0]
            t = round(above[0][1] - above[0][0] + 0.02, 2) if above else 0.0
            print(f"- d{d} {label}: {t} mm plastic above the bore")
            if t < 0.59:
                blocking.append(f"d{d} {label}: {t} mm")
        print(f"- d{d} pocket floor at z = {floor} mm, rim at z = {top:.2f} mm, pocket depth {top - floor:.2f} mm")
    print()

    # Barb wall
    print("## Hose barb\n")
    stem, bore, ridge = 3.0, 1.6, 3.6
    print(f"- stem wall {(stem - bore) / 2:.2f} mm (= ~2 lines with a 0.4 mm nozzle; PLA is brittle here)")
    print(f"- 3 mm ID tube on a {stem} mm stem: 0 % stretch on the stem, {100 * (ridge - 3) / 3:.0f} % on the ridges")
    print()

    # coupon_frame_fit ear: is there a screw hole left above the nut trap?
    m = load("coupon_frame_fit.stl")
    top = m.bounding_box()[5]
    ex, ey = 24.0, 31.4 / 2 + 4.0
    hole_ok = not open_ring(m, top - 0.1, ex + 2.2, ey)  # 2.2 mm from axis: inside a hex trap, outside an M3 hole
    print("## coupon_frame_fit ears\n")
    print(f"- coupon thickness {top:.2f} mm vs nut trap depth 2.6 mm: "
          + ("3.4 mm screw hole present above the trap" if hole_ok else
             "the hex trap goes all the way through, there is no 3.4 mm hole: the coupon can't show "
             "whether the clamp holes line up, and a nut can't be held"))
    if not hole_ok:
        blocking.append("coupon_frame_fit: nut trap goes through the ear")
    print()

    # Slides
    print("## Glass slides vs the pocket (75.4 x 25.4 mm, depth 1.1 mm)\n")
    pocket_l, pocket_w = 75.4, 25.4
    for label, (sl, sw) in SLIDES.items():
        fits = sl <= pocket_l - 0.1 and sw <= pocket_w - 0.1
        print(f"- {label}: " + ("fits" if fits else f"DOES NOT FIT (needs {sl + 0.4:.1f} x {sw + 0.4:.1f} pocket: "
                                                     f"regenerate with --slide {sl:g}x{sw:g})"))
    print()

    # Seal squeeze
    print("## Seal squeeze (groove 1.6 x 0.5 mm, clamp stops on the rim)\n")
    groove_d, rim = 0.5, 1.1
    print("| slide | cord 0.8 mm | cord 1.0 mm | clamp |")
    print("|---|---|---|---|")
    for t in (1.0, 1.1, 1.2):
        gap = groove_d + max(0.0, rim - t)  # space left for the cord when the clamp sits on the rim
        row = []
        for cord in (0.8, 1.0):
            h = min(cord, gap)
            row.append(f"{100 * (cord - h) / cord:.0f} %")
        clamp = "on the rim" if t <= rim else f"on the glass ({t - rim:.1f} mm proud)"
        print(f"| {t} mm | {row[0]} | {row[1]} | {clamp} |")
    print("\nStatic face seals usually run at 15-30 % squeeze. Groove fill with a 0.8 mm cord: "
          f"{100 * math.pi * 0.4 ** 2 / (1.6 * 0.5):.0f} % (fine, < 85 %).\n")

    # Nut trap
    print("## M3 nut trap\n")
    af = 5.9
    print(f"- trap {af} mm across flats vs nut {M3_NUT_AF} mm: {af - M3_NUT_AF:.1f} mm clearance; "
          f"corner {M3_NUT_AF / math.cos(math.pi / 6) / 2:.2f} > flat {af / 2:.2f} mm radius, so the nut can't spin")
    print(f"- trap depth 2.6 mm vs nut {M3_NUT_H} mm: nut sits 0.2 mm inside, the cell stands on its bottom glass anyway")
    print()

    named_risks(blocking)

    if blocking:
        print("BLOCKING: " + "; ".join(blocking))
    return 1 if (strict and blocking) else 0


# ---- the four named risks (1 Dec brief): numbers with their assumptions, not pass/fail on a printer ----
E_GPA = {"PLA": 3.5, "PETG": 2.0, "glass": 70.0}  # datasheet-typical; printed parts are often 10-30 % lower
CORD_FORCE = (0.1, 0.3, 0.5)  # N per mm of cord at 20-35 % squeeze: ASSUMED range for a 0.8 mm, 40-60 Shore A cord


def gasket_stack():
    """Cord squeeze over the print and glass tolerances. Space for the cord = groove depth + (pocket depth -
    slide thickness) while the clamp sits on the rim; if the slide is thicker than the pocket the clamp sits on
    the glass and the space is the groove depth alone."""
    rows = []
    for g in (0.4, 0.5, 0.6):  # printed groove depth (nominal 0.5, +-0.1 = half a layer either way)
        for pk in (1.0, 1.1, 1.2):  # printed pocket depth (nominal 1.1)
            for t in (1.0, 1.1, 1.2):  # slide thickness
                for cord in (0.75, 0.8, 0.85):  # cord diameter tolerance (assumed +-0.05)
                    space = g + max(0.0, pk - t)
                    sq = max(0.0, (cord - space) / cord)
                    rows.append((g, pk, t, cord, sq))
    return rows


def clamp_bending(p_t, material, f, span=48.0, strip_w=15.1, glass_w=25.0, glass_t=1.0):
    """Mid-span lift of the clamp + top slide between the screw lines (x = +-24) under the cord's push.

    Two clamp strips (window edge to plate edge, 15.1 mm wide) and the slide bend together; both screw-line
    support cases are given (simply supported = upper bound, built-in = lower bound)."""
    ei = 2 * E_GPA[material] * 1e3 * strip_w * p_t ** 3 / 12 + E_GPA["glass"] * 1e3 * glass_w * glass_t ** 3 / 12
    q = 2 * f  # both long sides of the groove push up
    return 5 * q * span ** 4 / (384 * ei), q * span ** 4 / (384 * ei)


def named_risks(blocking):
    print("## The four named risks (1 Dec brief)\n")

    print("### 1. Barb stem wall 0.7 mm\n")
    D, d = 3.0, 1.6
    z = math.pi * (D ** 4 - d ** 4) / (32 * D)
    for label, strength in (("in-layer (barb horizontal, as in v2)", 40.0), ("across layers (a vertical barb)", 15.0)):
        m = strength * z
        print(f"- {label}: section modulus {z:.2f} mm3, assumed printed strength {strength:.0f} MPa -> breaks at "
              f"~{m:.0f} N mm, i.e. **~{m / 10:.0f} N sideways at the barb tip** (10 mm lever)")
    print("- The horizontal v2 barbs bend along the layers (the strong direction); a vertical barb (e.g. in a new "
          "part) would be about 2.5 x weaker. Push the tube on straight; a sideways tug of a few newtons on the "
          "tube can snap a PLA barb. `coupon_barb`: 10 bends with the tube on is the acceptance test.\n")

    print("### 2. Plastic over the outlet bore (0.6 mm rule, 0.66 mm measured above)\n")
    print("- 0.66 mm = 3.3 layers at 0.2 mm: the slicer makes it 3 solid layers (100 % infill, no sparse infill "
          "possible). Leak path if a layer is under-extruded: bore -> groove -> outside the seal. It is the only "
          "place where water pressure and a 3-layer skin meet. Acceptance: dry bore test (guide step 3) shows no "
          "damp groove; if it fails, print at 0.15 mm layers (4 layers) before changing the model.\n")

    print("### 3. 0.8 mm cord squeeze over the tolerance stack\n")
    rows = gasket_stack()
    sqs = [r[4] for r in rows]
    leak = [r for r in rows if r[4] < 0.10]
    hard = [r for r in rows if r[4] > 0.40]
    nominal = [r for r in rows if r[0] == 0.5 and r[1] == 1.1 and r[3] == 0.8]
    print("- Nominal (groove 0.5, pocket 1.1, cord 0.8): slide 1.0 / 1.1 / 1.2 mm -> "
          + " / ".join(f"{100 * r[4]:.0f} %" for r in nominal))
    print(f"- Over groove 0.4-0.6, pocket 1.0-1.2, slide 1.0-1.2, cord 0.75-0.85 ({len(rows)} combinations): "
          f"{100 * min(sqs):.0f}-{100 * max(sqs):.0f} % squeeze; **{len(leak)} combinations under 10 % "
          f"(likely leak)**, {len(hard)} over 40 %.")
    worst = sorted(leak, key=lambda r: r[4])[:3]
    for g, pk, t, cord, sq in worst:
        print(f"  - groove {g}, pocket {pk}, slide {t}, cord {cord}: {100 * sq:.0f} %")
    print("- Conclusion: half a layer of print error decides between sealed and leaking. The design can't fix that; "
          "measuring can: on `coupon_frame_fit` measure pocket and groove depth with the slide and a feeler/paper, "
          "then pick cord 0.8 or 1.0 mm (or one or two 0.1 mm tape shims under the slide edge), so the squeeze "
          "lands in 15-30 %. The clamp bending below reduces the squeeze further in the middle.\n")

    print("### 4. 2 mm clamp (5 mm cell) vs 3 mm clamp (4 mm cell): lift in the middle under the cord's push\n")
    print("Two clamp strips + the 1.0 mm top slide bending together over the 48 mm between screw lines. The cord "
          f"force per mm is **assumed** ({', '.join(str(f) for f in CORD_FORCE)} N/mm): not measured. Range = "
          "built-in ... simply supported ends.\n")
    print("| clamp | material | " + " | ".join(f"f = {f} N/mm" for f in CORD_FORCE) + " |")
    print("|---|---|" + "---|" * len(CORD_FORCE))
    for t in (2.0, 3.0):
        for mat in ("PLA", "PETG"):
            cells = []
            for f in CORD_FORCE:
                hi, lo = clamp_bending(t, mat, f)
                cells.append(f"{lo:.2f}-{hi:.2f} mm")
            print(f"| {t:g} mm | {mat} | " + " | ".join(cells) + " |")
    hi2, _ = clamp_bending(2.0, "PETG", 0.3)
    print(f"\nThe nominal cord compression is 0.2-0.3 mm. A {hi2:.2f} mm lift (2 mm PETG clamp, 0.3 N/mm, "
          "simply supported) would take a large part of it in the middle of the long sides, which is where a leak "
          "would start. The 3 mm clamp cuts the lift by about 40 %. **Recommendation:** print the 4 mm cell + 3 mm clamp "
          "first (as the guide says); for the 5 mm cell use a 3 mm clamp with M3 x 10 screws (the README fallback). "
          "Acceptance: with the clamp tightened, a 0.05 mm feeler/thin paper must not slide between clamp and glass "
          "at mid-length; 10 min flow + paper towel shows no damp spot on the long sides.\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strict", action="store_true")
    sys.exit(report(ap.parse_args().strict))
