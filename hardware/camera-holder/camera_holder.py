"""Parametric camera holder for the flow cell v2 -> STL (design only: not printed or tested yet).

Two printed parts:
  holder_base    base plate that sits on the backlight (LED tracing pad), a light window under the
                 chamber, six stops that put the v2 cell in the same place every time, and a vertical
                 column with a millimetre scale. Printed as one piece, column up, no supports.
  holder_carriage  a sleeve that slides on the column (one M3 x 8 screw + nut locks it) and an arm
                 ending in a universal camera plate (window on the optical axis, M3 hole grid). The
                 camera-specific adapter is designed only after the camera is chosen and measured (#51, #57).

The scale on the column reads the distance from the chamber's mid-depth (4 mm cell) to the underside
of the camera plate, so a height setting can be written down and repeated.

    pip install manifold3d trimesh numpy matplotlib
    python hardware/camera-holder/camera_holder.py --preview

Origin: centre of the cell's viewing chamber in plan, z = 0 on the backlight. All dimensions in mm.
"""

import argparse
import importlib.util
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

HERE = Path(__file__).resolve().parent
EPS = 0.01

# The flow cell model is the single source of the cell's size.
_spec = importlib.util.spec_from_file_location("flow_cell", HERE.parent / "flow-cell" / "flow_cell.py")
flow_cell = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(flow_cell)


@dataclass
class Params:
    cell_depth: float = 4.0  # 4 mm cell; the 5 mm cell also fits (its mid-depth is 0.5 mm higher)
    slide_l: float = 75.0
    slide_w: float = 25.0
    glass_t: float = 1.1  # bottom slide under the cell frame

    base_t: float = 4.0
    base_x: float = 130.0  # along the cell
    base_y0: float = -42.0
    base_y1: float = 62.0
    window_x: float = 54.0  # light window under the cavity (cavity 49.6 x 15)
    window_y: float = 21.0

    stop_clear: float = 0.3  # gap between a stop and the cell frame
    stop_h: float = 4.0  # stop top 1.1 mm under the clamp on the 4 mm cell (5.0 left 0.1 mm: a 1.0 mm slide let the clamp land on the stops)

    col_x: float = 24.0  # column cross-section
    col_y: float = 14.0
    col_gap: float = 6.0  # between the clamp's edge and the column
    col_top: float = 192.0  # z of the column top (fits a 220 x 220 x 250 printer)
    rib_h: float = 24.0

    sleeve_h: float = 30.0
    sleeve_clear: float = 0.3  # per side
    sleeve_wall: float = 4.0
    sleeve_wall_screw: float = 6.5  # the wall with the M3 nut slot
    m3_clear: float = 3.4
    nut_af: float = 5.9
    nut_t: float = 2.6

    arm_w: float = 30.0
    arm_t: float = 6.0
    plate_x: float = 54.0
    plate_y: float = 44.0
    plate_window_d: float = 22.0
    grid: float = 10.0

    scale_from: int = 30  # scale ticks, as distances from the chamber mid-plane
    scale_to: int = 160

    def cell(self):
        return flow_cell.Params(chamber_depth=self.cell_depth, slide_l=self.slide_l, slide_w=self.slide_w)

    @property
    def cell_z0(self):
        """z of the cell frame's bottom face (it stands on its glued bottom slide)."""
        return self.base_t + self.glass_t

    @property
    def object_z(self):
        return self.cell_z0 + self.cell_depth / 2

    @property
    def col_y0(self):
        """Front face of the column (towards the cell)."""
        c = self.cell()
        return c.ear_y + c.ear_d / 2 + self.col_gap + self.sleeve_wall + self.sleeve_clear

    @property
    def sleeve_in(self):
        return self.col_x + 2 * self.sleeve_clear, self.col_y + 2 * self.sleeve_clear

    def distance_range(self):
        """Plate-underside distance from the chamber mid-plane, lowest and highest carriage position."""
        low = self.base_t + self.rib_h + 1.0
        high = self.col_top - self.sleeve_h
        return low - self.object_z, high - self.object_z


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    return Manifold.cube([sx, sy, sz]).translate([x - sx / 2, y - sy / 2, z])


def zcyl(d, h, x, y, z, seg=48):
    return Manifold.cylinder(h, d / 2, d / 2, circular_segments=seg).translate([x, y, z])


def ycyl(d, length, x, y0, z, seg=32):
    return Manifold.cylinder(length, d / 2, d / 2, circular_segments=seg).rotate([-90, 0, 0]).translate([x, y0, z])


def build_base(p: Params) -> Manifold:
    c = p.cell()
    yc = (p.base_y0 + p.base_y1) / 2
    base = box(p.base_x, p.base_y1 - p.base_y0, p.base_t, y=yc)
    base -= box(p.window_x, p.window_y, p.base_t + 2 * EPS, z=-EPS)

    # Stops: two each side (clear of the ears at |x| = 24 +- 5), one each end (clear of the barb at y = 0)
    z = p.base_t
    sy = c.frame_w / 2 + p.stop_clear
    for x in (-35.0, 35.0):
        for s in (-1, 1):
            base += box(8.0, 4.0, p.stop_h + p.glass_t, x=x, y=s * (sy + 2.0), z=z)
    sx = c.frame_l / 2 + p.stop_clear
    for s in (-1, 1):
        for y in (-10.0, 10.0):
            base += box(4.0, 6.0, p.stop_h + p.glass_t, x=s * (sx + 2.0), y=y, z=z)

    # Column with two side ribs and a back rib, and a scale on its +x face
    cy = p.col_y0 + p.col_y / 2
    col = box(p.col_x, p.col_y, p.col_top - p.base_t + EPS, y=cy, z=p.base_t - EPS)
    rib = Manifold.extrude(_triangle(p.rib_h, 16.0), 4.0)  # in the xz plane after rotation
    for s in (-1, 1):
        r = rib.rotate([90, 0, 0]).rotate([0, 0, 0 if s > 0 else 180])
        col += r.translate([s * p.col_x / 2, cy + 2.0, p.base_t - EPS])
    back = Manifold.extrude(_triangle(p.rib_h, 14.0), 4.0).rotate([90, 0, 90])
    col += back.translate([-2.0, p.col_y0 + p.col_y, p.base_t - EPS])
    for d in range(p.scale_from, p.scale_to + 1, 5):
        zt = p.object_z + d
        if zt > p.col_top - 1:
            break
        long = d % 10 == 0
        col -= box(1.2, 6.0 if long else 3.0, 0.8, x=p.col_x / 2 - 0.5, y=p.col_y0 + (3.0 if long else 1.5), z=zt - 0.4)
    return base + col


def _triangle(h, w):
    from manifold3d import CrossSection
    return CrossSection([[(0.0, 0.0), (w, 0.0), (0.0, h)]])


def build_carriage(p: Params) -> Manifold:
    ix, iy = p.sleeve_in
    y_front = p.col_y0 - p.sleeve_clear  # inner face of the front (arm-side) wall
    outer_y0 = y_front - p.sleeve_wall
    outer_y1 = y_front + iy + p.sleeve_wall_screw
    ox = ix + 2 * p.sleeve_wall
    sleeve = box(ox, outer_y1 - outer_y0, p.sleeve_h, y=(outer_y0 + outer_y1) / 2)
    sleeve -= box(ix, iy, p.sleeve_h + 2 * EPS, y=y_front + iy / 2, z=-EPS)
    # M3 screw through the back wall at mid-height, nut slot dropped in from the top
    zc = p.sleeve_h / 2
    wall0 = y_front + iy
    sleeve -= ycyl(p.m3_clear, p.sleeve_wall_screw + 2 * EPS, 0, wall0 - EPS, zc)
    nut_y = wall0 + p.sleeve_wall_screw / 2
    sleeve -= box(p.nut_af, p.nut_t, p.sleeve_h - zc + p.nut_af / 2 + EPS, y=nut_y, z=zc - p.nut_af / 2)

    arm = box(p.arm_w, outer_y0 - p.plate_y / 2 + EPS, p.arm_t, y=(outer_y0 + p.plate_y / 2) / 2)
    plate = box(p.plate_x, p.plate_y, p.arm_t)
    plate -= zcyl(p.plate_window_d, p.arm_t + 2 * EPS, 0, 0, -EPS)
    n = int(p.plate_x / 2 // p.grid)
    for i in range(-n, n + 1):
        for j in range(-int(p.plate_y / 2 // p.grid), int(p.plate_y / 2 // p.grid) + 1):
            x, y = i * p.grid, j * p.grid
            if np.hypot(x, y) < p.plate_window_d / 2 + 3.0 or abs(x) > p.plate_x / 2 - 3 or abs(y) > p.plate_y / 2 - 3:
                continue
            plate -= zcyl(p.m3_clear, p.arm_t + 2 * EPS, x, y, -EPS, seg=24)
    return sleeve + arm + plate


def cell_assembly(p: Params) -> Manifold:
    """The v2 cell + clamp + bottom glass as they sit on the holder (for collision checks)."""
    c = p.cell()
    cell = flow_cell.build(c).translate([0, 0, p.cell_z0])
    glass = box(c.slide_l, c.slide_w, p.glass_t, z=p.base_t)
    clamp = flow_cell.build_clamp(c).translate([0, 0, p.cell_z0 + c.thickness])
    return cell + glass + clamp


def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def is_solid_at(m: Manifold, pt) -> bool:
    return (m ^ Manifold.cube([0.05, 0.05, 0.05], center=True).translate(list(pt))).volume() > 0


def check(p: Params, base: Manifold, carriage: Manifold):
    for name, m in (("base", base), ("carriage", carriage)):
        t = to_trimesh(m)
        assert t.is_watertight and t.is_volume, f"{name} is not a closed solid"
        assert len(m.decompose()) == 1, f"{name} falls apart into loose pieces"
        lo, hi = np.asarray(m.bounding_box()[:3]), np.asarray(m.bounding_box()[3:])
        size = hi - lo
        assert size[0] <= 220 and size[1] <= 220 and size[2] <= 250, f"{name} {size} does not fit a 220x220x250 printer"
    assert abs(base.bounding_box()[2]) < 1e-6 and abs(carriage.bounding_box()[2]) < 1e-6, "parts must start on the bed"

    cell = cell_assembly(p)
    assert (cell ^ base).volume() < 1e-6, "the cell or its clamp collides with the holder base"
    # The cell is located: each stop is within stop_clear (+ 0.05) of the frame
    c = p.cell()
    for pt in ((35.0, c.frame_w / 2 + p.stop_clear + 0.05), (c.frame_l / 2 + p.stop_clear + 0.05, 10.0)):
        assert is_solid_at(base, (pt[0], pt[1], p.cell_z0 + 1.0)), f"no stop at {pt}"
    # The clamp must press the cell, not land on the stops, even on a thin (1.0 mm) bottom slide
    stop_top = p.base_t + p.stop_h + p.glass_t
    clamp_underside_thin = p.base_t + 1.0 + c.thickness
    assert clamp_underside_thin - stop_top >= 0.5, \
        f"stops reach {clamp_underside_thin - stop_top:.2f} mm under the clamp with a 1.0 mm slide: lower stop_h"
    # The light window is open under the whole cavity
    for x, y in ((0, 0), (c.cavity_l / 2 - 0.5, c.chamber_w / 2 - 0.5), (-c.cavity_l / 2 + 0.5, -c.chamber_w / 2 + 0.5)):
        assert not is_solid_at(base, (x, y, p.base_t / 2)), "light window does not clear the cavity"

    # Carriage at its lowest and highest position: no collision with the base, ribs or cell; window on axis
    lo, hi = p.distance_range()
    for d in (lo, hi):
        z = p.object_z + d
        placed = carriage.translate([0, 0, z])
        assert (placed ^ base).volume() < 1e-6, f"carriage collides with the base at distance {d:.0f} mm"
        assert (placed ^ cell).volume() < 1e-6, f"carriage collides with the cell at distance {d:.0f} mm"
        assert not is_solid_at(placed, (0, 0, z + p.arm_t / 2)), "camera window is not on the optical axis"
    assert lo <= 50 and hi >= 150, f"adjustable range {lo:.0f}-{hi:.0f} mm does not cover 50-150 mm"
    ix, iy = p.sleeve_in
    assert ix > p.col_x and iy > p.col_y, "sleeve does not slide on the column"


def preview(p: Params, base: Manifold, carriage: Manifold, path: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cell = cell_assembly(p)
    lo, hi = p.distance_range()
    fig, axes = plt.subplots(1, 2, figsize=(12, 7), gridspec_kw={"width_ratios": [1.3, 1]})

    def draw(ax, m, color, rotate, swap=False):
        for poly in m.rotate(rotate).slice(0).to_polygons():
            poly = np.vstack([poly, poly[:1]])
            if swap:
                poly = poly[:, ::-1]
            ax.fill(poly[:, 0], poly[:, 1], color=color, edgecolor="0.15", linewidth=0.6)

    # Side section on x = 0 (y, z): base, column, carriage at 60 mm and at the top, cell
    ax = axes[0]
    for m, col in ((base, "0.78"), (cell, "#7fb3d5"), (carriage.translate([0, 0, p.object_z + 60]), "#f5b041"),
                   (carriage.translate([0, 0, p.object_z + hi]), "#fad7a0")):
        draw(ax, m.translate([0.3, 0, 0]), col, [0, 90, 0], swap=True)
    ax.axhline(p.object_z, color="tab:blue", lw=0.8, ls="--")
    ax.annotate("chamber mid-plane = scale 0", (p.base_y0 + 2, p.object_z + 2), fontsize=8, color="tab:blue")
    ax.annotate("carriage at 60 mm", (-30, p.object_z + 60 + 8), fontsize=8)
    ax.annotate(f"top position {hi:.0f} mm", (-30, p.object_z + hi + 8), fontsize=8)
    ax.set_aspect("equal")
    ax.set_title(f"Side section (x = 0); plate-to-chamber distance {lo:.0f}-{hi:.0f} mm", fontsize=10)
    ax.set_xlabel("y (mm)")
    ax.set_ylabel("z (mm)")
    ax.grid(alpha=0.3)

    ax = axes[1]
    for m, col, z in ((base, "0.85", p.base_t / 2), (base, "0.6", p.cell_z0 + 1.0), (cell, "#7fb3d5", p.cell_z0 + 2.0),
                      (carriage.translate([0, 0, p.object_z + 60]), "#f5b041", p.object_z + 60 + 1)):
        for poly in m.slice(z).to_polygons():
            poly = np.vstack([poly, poly[:1]])
            ax.fill(poly[:, 0], poly[:, 1], color=col, edgecolor="0.15", linewidth=0.6, alpha=0.85)
    ax.set_aspect("equal")
    ax.set_title("Plan: base, stops, cell (blue), camera plate (orange)", fontsize=10)
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.grid(alpha=0.3)
    fig.suptitle("AquaSentinel camera holder (design, not printed yet)", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "stl")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--slide", default="75x25", help="slide size the cell was printed for, e.g. 76x26")
    args = ap.parse_args()
    sl, sw = (float(v) for v in args.slide.lower().split("x"))
    p = Params(slide_l=sl, slide_w=sw)
    base, carriage = build_base(p), build_carriage(p)
    check(p, base, carriage)
    out = args.out if args.slide == "75x25" else args.out / f"slide_{args.slide}"
    out.mkdir(parents=True, exist_ok=True)
    for name, m in (("holder_base", base), ("holder_carriage", carriage)):
        t = to_trimesh(m)
        t.export(out / f"{name}.stl")
        print(f"{name}.stl  {np.ptp(t.bounds, axis=0).round(1).tolist()} mm, {t.volume / 1000:.1f} cm3 (checks passed)")
    lo, hi = p.distance_range()
    print(f"camera plate to chamber mid-plane: {lo:.0f}-{hi:.0f} mm")
    if args.preview:
        preview(p, base, carriage, HERE / "preview.png")
        print("preview -> preview.png")


if __name__ == "__main__":
    main()
