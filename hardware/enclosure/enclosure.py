"""Parametric electronics enclosure for AquaSentinel -> STL (base + lid).

Holds the Arduino UNO Q, a 400-hole breadboard, the two D4184 MOSFET modules
and the 12 V jack, away from the water:

  * UNO Q on 8 mm standoffs (standard UNO hole pattern), its USB-C lined up
    with a cut-out in the left wall so the camera's OTG adapter plugs straight in
  * cable holes low in the back wall, so outside cables hang in drip loops
  * vent slots high on the long walls, hidden under the lid's skirt: air gets
    in, drips don't
  * lid: thin window over the UNO Q's LED matrix (print the lid in clear PETG
    and the matrix glows through), 16 mm reset-button hole, access hole for the
    board's power button, sound holes for the buzzer

    pip install manifold3d trimesh matplotlib
    python hardware/enclosure/enclosure.py --preview

Coordinates: origin at the inside corner of the base (front-left, on the
floor), x along the length, y towards the back, z up. All dimensions in mm.
UNO Q positions come from Arduino's mechanical drawing
(docs-content/.../uno-q/datasheet/assets/mechanical_drawing_unoq.svg).
"""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

OUT = Path(__file__).resolve().parent
SEGMENTS = 48
EPS = 0.01

# UNO Q, in board coordinates (origin = bottom-left corner seen from the top, USB-C on the left edge).
BOARD_W, BOARD_D = 68.58, 53.34
BOARD_HOLES = [(13.97, 2.54), (15.24, 50.80), (66.04, 7.62), (66.04, 35.56)]
USB_C_Y = 37.8  # centre of the USB-C receptacle along the left edge
LED_MATRIX = (31.6, 4.5, 58.4, 20.2)  # x0, y0, x1, y1
POWER_BUTTON = (6.0, 49.3)


@dataclass
class Params:
    wall: float = 2.4
    floor: float = 2.4
    inner_x: float = 170.0
    inner_y: float = 94.0
    inner_h: float = 38.0  # floor to the underside of the lid

    # UNO Q placement (board origin, in inner coordinates)
    board_x: float = 1.0  # close to the left wall so the USB-C reaches the cut-out
    board_y: float = 8.0
    standoff_h: float = 8.0  # clears the ~5 mm connectors under the board
    standoff_d: float = 6.5
    screw_hole_d: float = 2.6  # M3 self-tapping into PETG
    pcb_t: float = 1.6
    usb_cut_w: float = 14.0  # room for the OTG adapter's overmould
    usb_cut_h: float = 8.0

    # Other parts (x0, y0, x1, y1 footprints)
    breadboard: tuple = (78.0, 8.0, 161.5, 62.5)  # 83.5 x 54.5
    mosfet_bays: tuple = ((76.0, 66.0, 118.0, 87.0), (121.0, 66.0, 163.0, 87.0))
    rail_h: float = 3.0
    rail_w: float = 1.6

    # Corner pillars for the lid screws
    pillar_r: float = 4.5
    pillar_inset: float = 2.5

    # Cable holes in the back wall: (x centre, diameter)
    cable_holes: tuple = ((22.0, 10.0), (50.0, 6.5), (97.0, 6.5), (142.0, 6.5))
    cable_hole_z: float = 10.0

    # Vent slots high on the front and back walls
    vent_w: float = 2.2
    vent_h: float = 5.0
    vent_pitch: float = 6.0
    vent_top_gap: float = 3.0  # below the top of the wall

    # Lid
    lid_t: float = 2.4
    skirt_gap: float = 1.2  # air gap between skirt and wall
    skirt_t: float = 1.6
    skirt_h: float = 10.0
    lid_hole_d: float = 3.4
    window_t: float = 0.6  # plastic left over the LED matrix
    window_margin: float = 2.0
    reset_button_d: float = 16.2
    reset_button_xy: tuple = (40.0, 80.0)
    power_access_d: float = 5.0
    buzzer_xy: tuple = (120.0, 35.0)
    buzzer_hole_d: float = 2.0

    @property
    def outer_x(self):
        return self.inner_x + 2 * self.wall

    @property
    def outer_y(self):
        return self.inner_y + 2 * self.wall

    @property
    def wall_top(self):
        return self.inner_h  # inside z of the wall top (= lid underside)

    @property
    def pillars(self):
        i = self.pillar_inset
        return [(i, i), (self.inner_x - i, i), (i, self.inner_y - i), (self.inner_x - i, self.inner_y - i)]

    @property
    def board_rect(self):
        return (self.board_x, self.board_y, self.board_x + BOARD_W, self.board_y + BOARD_D)

    @property
    def usb_center(self):
        z = self.standoff_h + self.pcb_t + 1.6  # receptacle centre ~1.6 mm above the board
        return self.board_y + USB_C_Y, z

    def board_point(self, bx, by):
        return self.board_x + bx, self.board_y + by

    def validate(self):
        problems = []
        rects = {"UNO Q": self.board_rect, "breadboard": self.breadboard,
                 **{f"MOSFET bay {i + 1}": r for i, r in enumerate(self.mosfet_bays)}}
        names = list(rects)
        for i, a in enumerate(names):
            ax0, ay0, ax1, ay1 = rects[a]
            if ax0 < 0 or ay0 < 0 or ax1 > self.inner_x or ay1 > self.inner_y:
                problems.append(f"{a} doesn't fit inside the box")
            for b in names[i + 1:]:
                bx0, by0, bx1, by1 = rects[b]
                if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                    problems.append(f"{a} overlaps {b}")
            for px, py in self.pillars:
                cx, cy = min(max(px, ax0), ax1), min(max(py, ay0), ay1)
                if np.hypot(px - cx, py - cy) < self.pillar_r + 0.5:
                    problems.append(f"{a} hits a lid pillar at ({px:g}, {py:g})")
        z_top = self.standoff_h + self.pcb_t + 20
        if z_top > self.inner_h:
            problems.append("less than 20 mm above the board for jumper wires: raise inner_h")
        _, uz = self.usb_center
        if uz + self.usb_cut_h / 2 > self.inner_h - self.vent_top_gap - self.vent_h:
            problems.append("USB cut-out runs into the vent slots")
        if problems:
            raise ValueError("; ".join(problems))


# --- primitives ---------------------------------------------------------------------

def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, h, d):
    return Manifold.cylinder(h, d / 2, d / 2, circular_segments=SEGMENTS).translate([x, y, z0])


def cyl_y(x, z, y0, length, d):
    """Cylinder along +y (for holes through the back wall)."""
    return Manifold.cylinder(length, d / 2, d / 2, circular_segments=SEGMENTS).rotate([-90, 0, 0]).translate([x, y0, z])


# --- parts --------------------------------------------------------------------------

def build_base(p: Params) -> Manifold:
    p.validate()
    w = p.wall
    shell = box(-w, -w, -p.floor, p.inner_x + w, p.inner_y + w, p.wall_top)
    shell -= box(0, 0, 0, p.inner_x, p.inner_y, p.wall_top + EPS)

    for bx, by in BOARD_HOLES:
        x, y = p.board_point(bx, by)
        shell += cyl(x, y, -EPS, p.standoff_h + EPS, p.standoff_d)
    for x, y in p.pillars:  # the pillars overlap the walls, so the corners print solid
        shell += cyl(x, y, -EPS, p.wall_top + EPS, 2 * p.pillar_r)
    # Locating rails: an L just outside each corner of the MOSFET bays and the breadboard.
    # Both arms include the outer corner square, so they overlap into one solid.
    arm, rw = 8.0, p.rail_w
    for x0, y0, x1, y1 in (*p.mosfet_bays, p.breadboard):
        for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            x_out = (cx - rw, cx) if sx > 0 else (cx, cx + rw)
            y_out = (cy - rw, cy) if sy > 0 else (cy, cy + rw)
            x_arm = (cx - rw, cx + arm) if sx > 0 else (cx - arm, cx + rw)
            y_arm = (cy - rw, cy + arm) if sy > 0 else (cy - arm, cy + rw)
            shell += box(x_arm[0], y_out[0], -EPS, x_arm[1], y_out[1], p.rail_h)
            shell += box(x_out[0], y_arm[0], -EPS, x_out[1], y_arm[1], p.rail_h)

    cuts = []
    for bx, by in BOARD_HOLES:
        x, y = p.board_point(bx, by)
        cuts.append(cyl(x, y, 0.8, p.standoff_h + 1, p.screw_hole_d))  # blind hole, floor stays closed
    for x, y in p.pillars:
        cuts.append(cyl(x, y, p.wall_top - 12, 12 + EPS, p.screw_hole_d))
    uy, uz = p.usb_center
    cuts.append(box(-w - EPS, uy - p.usb_cut_w / 2, uz - p.usb_cut_h / 2, EPS, uy + p.usb_cut_w / 2,
                    uz + p.usb_cut_h / 2))
    for x, d in p.cable_holes:
        cuts.append(cyl_y(x, p.cable_hole_z, p.inner_y - EPS, w + 2 * EPS, d))
    z1 = p.wall_top - p.vent_top_gap
    z0 = z1 - p.vent_h
    for y_wall in (-w - EPS, p.inner_y - EPS):
        x = 18.0
        while x + p.vent_w < p.inner_x - 18:
            cuts.append(box(x, y_wall, z0, x + p.vent_w, y_wall + w + 2 * EPS, z1))
            x += p.vent_pitch
    for c in cuts:
        shell -= c
    return shell


def build_lid(p: Params) -> Manifold:
    """Lid in assembled position: its underside rests on the wall tops at z = wall_top."""
    w, g, s = p.wall, p.skirt_gap, p.skirt_t
    x0, y0 = -w - g - s, -w - g - s
    x1, y1 = p.inner_x + w + g + s, p.inner_y + w + g + s
    top = p.wall_top + p.lid_t
    lid = box(x0, y0, p.wall_top, x1, y1, top)
    skirt = box(x0, y0, p.wall_top - p.skirt_h, x1, y1, p.wall_top + EPS)
    skirt -= box(x0 + s, y0 + s, p.wall_top - p.skirt_h - EPS, x1 - s, y1 - s, p.wall_top + 2 * EPS)
    lid += skirt

    cuts = [cyl(x, y, p.wall_top - EPS, p.lid_t + 2 * EPS, p.lid_hole_d) for x, y in p.pillars]
    mx0, my0, mx1, my1 = LED_MATRIX
    ax0, ay0 = p.board_point(mx0, my0)
    ax1, ay1 = p.board_point(mx1, my1)
    m = p.window_margin
    cuts.append(box(ax0 - m, ay0 - m, p.wall_top - EPS, ax1 + m, ay1 + m, top - p.window_t))
    rx, ry = p.reset_button_xy
    cuts.append(cyl(rx, ry, p.wall_top - EPS, p.lid_t + 2 * EPS, p.reset_button_d))
    px, py = p.board_point(*POWER_BUTTON)
    cuts.append(cyl(px, py, p.wall_top - EPS, p.lid_t + 2 * EPS, p.power_access_d))
    bx, by = p.buzzer_xy
    for dx in (-5, 0, 5):
        for dy in (-5, 0, 5):
            cuts.append(cyl(bx + dx, by + dy, p.wall_top - EPS, p.lid_t + 2 * EPS, p.buzzer_hole_d))
    for c in cuts:
        lid -= c
    return lid


def lid_for_printing(lid: Manifold, p: Params) -> Manifold:
    """Flip the lid so its top face lies on the print bed."""
    flipped = lid.rotate([180, 0, 0])
    lo = flipped.bounding_box()[2]
    return flipped.translate([0, 0, -lo])


# --- checks -------------------------------------------------------------------------

def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def solid_at(m: Manifold, pt) -> bool:
    return (m ^ Manifold.cube([0.05, 0.05, 0.05], center=True).translate(list(pt))).volume() > 0


def check(p: Params, base: Manifold, lid: Manifold):
    for name, part in (("base", base), ("lid", lid)):
        t = to_trimesh(part)
        assert t.is_watertight and t.is_volume, f"{name} is not a closed solid"
    assert (base ^ lid).volume() < 1e-6, "lid collides with the base"

    uy, uz = p.usb_center
    lid_mid = p.wall_top + p.lid_t / 2
    window = (*p.board_point(45.0, 12.4),)
    open_points = [
        ("USB-C cut-out", base, (-p.wall / 2, uy, uz)),
        ("inside of the box", base, (p.inner_x / 2, p.inner_y / 2, p.inner_h / 2)),
        ("lid screw hole", lid, (*p.pillars[0], lid_mid)),
        ("reset button hole", lid, (*p.reset_button_xy, lid_mid)),
        ("power button access", lid, (*p.board_point(*POWER_BUTTON), lid_mid)),
        ("LED window pocket", lid, (*window, p.wall_top + 0.3)),
        ("buzzer hole", lid, (*p.buzzer_xy, lid_mid)),
        *[(f"cable hole at x={x:g}", base, (x, p.inner_y + p.wall / 2, p.cable_hole_z)) for x, _ in p.cable_holes],
        *[(f"standoff hole {h}", base, (*p.board_point(*h), p.standoff_h - 1)) for h in BOARD_HOLES],
    ]
    first = p.board_point(*BOARD_HOLES[0])
    solid_points = [
        ("standoff wall", base, (first[0] + p.standoff_d / 2 - 0.4, first[1], p.standoff_h / 2)),
        ("floor under a standoff", base, (*first, -p.floor / 2)),
        ("lid screw pillar", base, (p.pillars[0][0] + p.pillar_r - 0.5, p.pillars[0][1], p.inner_h / 2)),
        ("thin LED window", lid, (*window, p.wall_top + p.lid_t - p.window_t / 2)),
        ("lid skirt", lid, (-p.wall - p.skirt_gap - p.skirt_t / 2, p.inner_y / 2, p.wall_top - 4)),
    ]
    for name, part, pt in open_points:
        assert not solid_at(part, pt), f"{name} should be open at {pt}"
    for name, part, pt in solid_points:
        assert solid_at(part, pt), f"{name} should be solid at {pt}"


# --- preview ------------------------------------------------------------------------

def preview(p: Params, base: Manifold, lid: Manifold, path: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.patches as patches
    import matplotlib.pyplot as plt
    from matplotlib.path import Path as MplPath

    def fill(ax, polys, colour="0.78"):
        """Draw a cross-section; holes stay empty (even-odd fill of one compound path)."""
        verts, codes = [], []
        for poly in polys:
            verts += [*poly, poly[0]]
            codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(poly) - 1) + [MplPath.CLOSEPOLY]
        if verts:
            ax.add_patch(patches.PathPatch(MplPath(verts, codes), facecolor=colour, edgecolor="0.15",
                                           linewidth=0.7))
            ax.autoscale_view()

    def rect(ax, r, label, colour):
        x0, y0, x1, y1 = r
        ax.add_patch(patches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=True, alpha=0.25, color=colour))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, ha="center", va="center", fontsize=9)

    fig = plt.figure(figsize=(13, 10))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.25, 1])

    ax = fig.add_subplot(grid[0, :])
    fill(ax, base.slice(4.0).to_polygons())
    rect(ax, p.board_rect, "Arduino UNO Q", "#1f78b4")
    rect(ax, p.breadboard, "breadboard", "#33a02c")
    for i, r in enumerate(p.mosfet_bays):
        rect(ax, r, f"MOSFET {i + 1}", "#ff7f00")
    rect(ax, (8, 66, 68, 90), "12 V jack, wiring", "#999999")
    ax.annotate("USB-C → camera", xy=(-p.wall, p.usb_center[0]), xytext=(-40, p.usb_center[0]),
                arrowprops={"arrowstyle": "->"}, va="center", fontsize=9)
    ax.set_title("Base, plan section 4 mm above the floor, with part footprints", fontsize=11)
    ax.set_aspect("equal")
    ax.set_xlim(-48, p.inner_x + 8)

    ax = fig.add_subplot(grid[1, 0])
    fill(ax, lid.slice(p.wall_top + 0.3).to_polygons(), "0.7")
    labels = {
        "LED window\n(0.6 mm thin)": p.board_point(45.0, 12.4),
        "reset\nbutton": p.reset_button_xy,
        "power\nbutton": p.board_point(*POWER_BUTTON),
        "buzzer": (p.buzzer_xy[0], p.buzzer_xy[1] - 10),
    }
    for text, (x, y) in labels.items():
        ax.text(x, y, text, ha="center", va="center", fontsize=8)
    ax.set_title("Lid from above (section just under its top surface)", fontsize=10)
    ax.set_aspect("equal")

    ax = fig.add_subplot(grid[1, 1])
    uy = p.usb_center[0]
    # Rotate the y = uy plane onto z = 0: coordinates become (x, z).
    fill(ax, base.translate([0, -uy, 0]).rotate([-90, 0, 0]).slice(0).to_polygons())
    fill(ax, lid.translate([0, -uy, 0]).rotate([-90, 0, 0]).slice(0).to_polygons(), "0.6")
    ax.set_title("Side section through the USB-C cut-out", fontsize=10)
    ax.set_aspect("equal")

    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT / "stl")
    ap.add_argument("--preview", action="store_true", help="also write preview.png (needs matplotlib)")
    args = ap.parse_args()

    p = Params()
    base, lid = build_base(p), build_lid(p)
    check(p, base, lid)
    args.out.mkdir(parents=True, exist_ok=True)
    to_trimesh(base).export(args.out / "enclosure_base.stl")
    to_trimesh(lid_for_printing(lid, p)).export(args.out / "enclosure_lid.stl")
    plastic = (base.volume() + lid.volume()) / 1000
    print("enclosure_base.stl, enclosure_lid.stl (checks passed)")
    print(f"  outside {p.outer_x:.1f} x {p.outer_y:.1f} mm, base height {p.inner_h + p.floor:.1f} mm, "
          f"lid {p.outer_x + 2 * (p.skirt_gap + p.skirt_t):.1f} x {p.outer_y + 2 * (p.skirt_gap + p.skirt_t):.1f} mm")
    print(f"  plastic ~ {plastic:.0f} cm3 (~{plastic * 1.27:.0f} g PETG)")
    if args.preview:
        preview(p, base, lid, OUT / "preview.png")
        print("  preview -> preview.png")


if __name__ == "__main__":
    main()
