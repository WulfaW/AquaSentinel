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

    if blocking:
        print("BLOCKING: " + "; ".join(blocking))
    return 1 if (strict and blocking) else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strict", action="store_true")
    sys.exit(report(ap.parse_args().strict))
