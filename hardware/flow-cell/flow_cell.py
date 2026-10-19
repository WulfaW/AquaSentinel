"""Parametric AquaSentinel flow cell -> STL.

A printed frame with a through-cavity, closed by two glass microscope slides:
the bottom slide is glued flat under the frame, the top slide sits in a pocket.
Mesh strips in two slots keep the Daphnia in the middle chamber while water
flows from the inlet barb (low, -x end) to the outlet barb (high, +x end, so
bubbles are swept out).

    pip install manifold3d trimesh
    python hardware/flow-cell/flow_cell.py              # depths 3.5, 4 and 5 mm
    python hardware/flow-cell/flow_cell.py --depth 4.5  # one custom depth

Origin: centre of the frame's bottom face. x = flow direction, z = up.
All dimensions in mm.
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


@dataclass
class Params:
    # Glass microscope slides (standard 75 x 25 x 1 mm; measure yours)
    slide_l: float = 75.0
    slide_w: float = 25.0
    slide_t: float = 1.1  # top pocket depth; slides are 1.0–1.2 mm thick
    slide_clearance: float = 0.4  # total, so the slide drops into the pocket

    wall: float = 3.0  # frame material outside the slide pocket

    # Chamber the camera looks at
    chamber_l: float = 40.0
    chamber_w: float = 15.0
    chamber_depth: float = 4.0  # water depth; keeps animals in the focal plane

    # Inlet/outlet side of the mesh
    plenum_l: float = 4.0
    mesh_slot_w: float = 0.8  # fits one layer of mesh plus silicone
    mesh_slot_ext: float = 1.5  # how far the slot reaches into each side wall

    # Hose barbs for 3 mm ID silicone tubing
    bore_d: float = 1.6
    barb_stem_d: float = 3.0
    barb_ridge_d: float = 3.6
    barb_len: float = 10.0
    barb_ridges: int = 2

    min_land: float = 3.0  # glue margin around the cavity
    min_skin: float = 0.6  # plastic between a bore and the top slide pocket (3 layers at 0.2 mm)

    @property
    def frame_l(self):
        return self.slide_l + self.slide_clearance + 2 * self.wall

    @property
    def frame_w(self):
        return self.slide_w + self.slide_clearance + 2 * self.wall

    @property
    def thickness(self):
        return self.chamber_depth + self.slide_t

    @property
    def cavity_l(self):
        return self.chamber_l + 2 * (self.mesh_slot_w + self.plenum_l)

    @property
    def inlet_z(self):
        # As low as possible without the barb going below the print bed.
        return max(self.barb_ridge_d / 2 + 0.2, self.bore_d / 2 + 0.4)

    @property
    def outlet_z(self):
        # As high as the pocket skin allows, to carry bubbles out.
        return max(self.inlet_z, self.chamber_depth - self.bore_d / 2 - self.min_skin)

    def validate(self):
        problems = []
        side_land = (self.slide_w - self.chamber_w) / 2
        end_land = (self.slide_l - self.cavity_l) / 2
        if side_land < self.min_land:
            problems.append(f"side glue land {side_land:.1f} mm < {self.min_land} mm: narrow the chamber")
        if end_land < self.min_land:
            problems.append(f"end glue land {end_land:.1f} mm < {self.min_land} mm: shorten the chamber")
        if self.chamber_w / 2 + self.mesh_slot_ext >= self.slide_w / 2:
            problems.append("mesh slot reaches past the slide: reduce mesh_slot_ext")
        if self.outlet_z + self.barb_ridge_d / 2 > self.thickness:
            problems.append("outlet barb sticks out above the frame: increase chamber_depth")
        for name, z in (("inlet", self.inlet_z), ("outlet", self.outlet_z)):
            skin = self.chamber_depth - (z + self.bore_d / 2)
            if skin < self.min_skin - 1e-9:
                problems.append(f"{name} bore leaves {skin:.2f} mm under the slide pocket "
                                f"(< {self.min_skin} mm): increase chamber_depth")
        if problems:
            raise ValueError("; ".join(problems))


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    """Box centred on (x, y) in plan, from z to z + sz."""
    return Manifold.cube([sx, sy, sz]).translate([x - sx / 2, y - sy / 2, z])


def x_cylinder(length, r_start, r_end, x_start, z, direction):
    """Cylinder/cone along ±x starting at x_start, at height z on the centre line."""
    c = Manifold.cylinder(length, r_start, r_end, circular_segments=SEGMENTS)
    return c.rotate([0, 90 * direction, 0]).translate([x_start, 0, z])


def barb(p: Params, x_start, z, direction):
    """Hose barb pointing along ±x. Ridges widen toward the frame so tubing pushes on but grips."""
    r_stem, r_ridge = p.barb_stem_d / 2, p.barb_ridge_d / 2
    ridge_l = 2.0
    body = x_cylinder(p.barb_len, r_stem, r_stem, x_start, z, direction)
    for i in range(p.barb_ridges):
        offset = 1.0 + i * (ridge_l + 1.0)
        body += x_cylinder(ridge_l, r_ridge, r_stem, x_start + direction * offset, z, direction)
    return body


def build(p: Params) -> Manifold:
    p.validate()
    half_l = p.frame_l / 2
    cell = box(p.frame_l, p.frame_w, p.thickness)
    cell += barb(p, half_l - EPS, p.inlet_z, -1).translate([-2 * half_l + 2 * EPS, 0, 0])
    cell += barb(p, half_l - EPS, p.outlet_z, +1)

    cuts = [
        # Top slide pocket
        box(p.slide_l + p.slide_clearance, p.slide_w + p.slide_clearance, p.slide_t + EPS,
            z=p.chamber_depth),
        # Chamber + plenums, open at the bottom (closed by the bottom slide)
        box(p.cavity_l, p.chamber_w, p.chamber_depth + 2 * EPS, z=-EPS),
    ]
    # Mesh slots, reaching into the side walls
    for side in (-1, 1):
        x = side * (p.chamber_l / 2 + p.mesh_slot_w / 2)
        cuts.append(box(p.mesh_slot_w, p.chamber_w + 2 * p.mesh_slot_ext, p.chamber_depth + 2 * EPS, x=x, z=-EPS))
    # Bores from barb tip into the plenum
    bore_r = p.bore_d / 2
    reach = half_l + p.barb_len + 1
    cuts.append(x_cylinder(reach, bore_r, bore_r, 0, p.inlet_z, -1))
    cuts.append(x_cylinder(reach, bore_r, bore_r, 0, p.outlet_z, +1))

    for c in cuts:
        cell -= c
    return cell


def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def is_solid_at(m: Manifold, pt) -> bool:
    probe = Manifold.cube([0.05, 0.05, 0.05], center=True).translate(list(pt))
    return (m ^ probe).volume() > 0


def check(p: Params, m: Manifold, mesh: trimesh.Trimesh):
    """Geometry sanity checks: closed solid, open channels, solid where it should be."""
    assert mesh.is_watertight and mesh.is_volume, "mesh is not a closed solid"
    half_l = p.frame_l / 2
    open_points = [
        (-half_l - p.barb_len + 0.5, 0, p.inlet_z),  # inlet barb tip bore
        (-half_l + 1.0, 0, p.inlet_z),  # inlet bore inside the frame end
        (-p.cavity_l / 2 + 1.0, 0, p.inlet_z),  # inlet plenum
        (0, 0, p.chamber_depth / 2),  # chamber centre
        (p.chamber_l / 2 + p.mesh_slot_w / 2, p.chamber_w / 2 + p.mesh_slot_ext / 2, 1.0),  # slot in side wall
        (half_l - 1.0, 0, p.outlet_z),  # outlet bore inside the frame end
        (half_l + p.barb_len - 0.5, 0, p.outlet_z),  # outlet barb tip bore
        (0, 0, p.thickness - 0.3),  # top slide pocket
    ]
    solid_points = [
        (0, p.chamber_w / 2 + 1.0, 1.0),  # side wall beside the chamber
        (-half_l + 1.0, 0, min(p.inlet_z + p.bore_d / 2 + 0.5, p.thickness - 0.3)),  # frame end above the inlet bore
        (-half_l - 1.0, 0, p.inlet_z + p.bore_d / 2 + 0.4),  # inlet barb wall
    ]
    for pt in open_points:
        assert not is_solid_at(m, pt), f"expected open space at {pt}"
    for pt in solid_points:
        assert is_solid_at(m, pt), f"expected solid material at {pt}"


def describe(p: Params, mesh: trimesh.Trimesh) -> str:
    (x0, y0, z0), (x1, y1, z1) = mesh.bounds
    water_ml = p.cavity_l * p.chamber_w * p.chamber_depth / 1000
    return "\n".join([
        f"  frame {p.frame_l:.1f} x {p.frame_w:.1f} x {p.thickness:.1f} mm, "
        f"overall with barbs {x1 - x0:.1f} x {y1 - y0:.1f} x {z1 - z0:.1f} mm",
        f"  chamber {p.chamber_l:g} x {p.chamber_w:g} x {p.chamber_depth:g} mm; "
        f"water volume ~ {water_ml:.1f} ml incl. plenums",
        f"  mesh strips: 2 x {p.chamber_w + 2 * p.mesh_slot_ext - 0.3:.1f} x {p.chamber_depth:.1f} mm",
        f"  inlet axis z = {p.inlet_z:.2f} mm, outlet axis z = {p.outlet_z:.2f} mm",
        f"  plastic ~ {mesh.volume / 1000:.1f} cm3",
    ])


def preview(p: Params, solid: Manifold, path: Path):
    """Plan, side and cross sections for the README. Needs matplotlib."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def draw(ax, polygons, title, xlabel, ylabel, swap=False):
        for poly in polygons:
            poly = np.vstack([poly, poly[:1]])
            if swap:
                poly = poly[:, ::-1]
            ax.fill(poly[:, 0], poly[:, 1], color="0.78", edgecolor="0.15", linewidth=0.7)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=10)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.3)

    fig = plt.figure(figsize=(12, 9))
    grid = fig.add_gridspec(3, 3, height_ratios=[2.2, 1, 1])
    z_mid = p.chamber_depth / 2
    draw(fig.add_subplot(grid[0, :]), solid.slice(z_mid).to_polygons(),
         f"Plan section at z = {z_mid:g} mm: chamber, mesh slots, plenums (inlet left, outlet right)",
         "x (mm)", "y (mm)")
    # Rotate the y = 0 plane onto z = 0, then slice it: coordinates become (x, z).
    side = fig.add_subplot(grid[1, :])
    draw(side, solid.rotate([-90, 0, 0]).slice(0).to_polygons(),
         f"Side section on the centre line: inlet bore z = {p.inlet_z:.1f} mm, outlet z = {p.outlet_z:.1f} mm, "
         "top slide pocket", "x (mm)", "z (mm)")
    # Rotate the x = 0 plane onto z = 0: coordinates become (z, y); swap to plot (y, z).
    cross = fig.add_subplot(grid[2, 1])
    draw(cross, solid.rotate([0, 90, 0]).slice(0).to_polygons(),
         "Cross section at x = 0", "y (mm)", "z (mm)", swap=True)
    fig.suptitle(f"AquaSentinel flow cell, chamber depth {p.chamber_depth:g} mm", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--depth", type=float, action="append", help="chamber depth, mm (repeatable)")
    ap.add_argument("--out", type=Path, default=OUT / "stl")
    ap.add_argument("--preview", action="store_true", help="also write a preview PNG per depth (needs matplotlib)")
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for depth in args.depth or [3.5, 4.0, 5.0]:
        p = Params(chamber_depth=depth)
        solid = build(p)
        mesh = to_trimesh(solid)
        check(p, solid, mesh)
        path = args.out / f"flow_cell_d{depth:g}.stl"
        mesh.export(path)
        print(f"{path.name}  (checks passed)\n{describe(p, mesh)}")
        if args.preview:
            png = OUT / f"preview_d{depth:g}.png"
            preview(p, solid, png)
            print(f"  preview -> {png.name}")


if __name__ == "__main__":
    main()
