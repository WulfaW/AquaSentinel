"""Independent mechanical audit of every printable STL in hardware/ (reads the files, not the models).

Each generator (flow_cell.py, camera_holder.py, enclosure.py, ...) checks its own model. This script
re-reads the *exported* STL files the way a slicer and an assembler would see them, so a mistake in a
generator can't hide behind its own checks:

  per part   closed/manifold/winding, loose bodies, real outer size, sits on the bed, fits the bed,
             first-layer contact and tipping risk, floating islands, overhangs and the longest
             unsupported reach, wall and skin thickness (rays from every face), screw holes and nut
             traps vs ISO M3 sizes, a better print orientation if one exists, filament (g, m) and cost,
             PLA vs PETG choice, regenerated-vs-committed drift
  assemblies placed parts (from the generators, from a JSON manifest or from a GLB scene): pairwise
             interference volume and minimum gap, screw stacks (clamped length, thread engagement,
             where the tip ends)

    pip install manifold3d trimesh numpy
    python hardware/audit/mech_audit.py                       # report on stdout (Markdown)
    python hardware/audit/mech_audit.py --out report.md       # ... into a file
    python hardware/audit/mech_audit.py --strict              # exit 1 on a blocking finding (CI)
    python hardware/audit/mech_audit.py --assembly scene.glb  # also check a GLB / JSON assembly
    python hardware/audit/mech_audit.py --regen               # rebuild with the generators, compare

Everything here is geometry and simple beam/tolerance arithmetic. Nothing in this report has been
checked on a printer, with real glass, screws or water. "Passes the audit" is not "ready to produce":
the report lists, per part, which physical checks are still open.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

ROOT = Path(__file__).resolve().parents[2]
HW = ROOT / "hardware"

# ---- assumptions (all editable on the command line or here; none of them is a measured value) ----
BED = (220.0, 220.0, 250.0)  # printer build volume, mm: same assumption as the generators; Kerem's printer not recorded
LAYER = 0.2
NOZZLE = 0.4
DENSITY = {"PLA": 1.24, "PETG": 1.27}  # g/cm3, typical datasheet values
FILAMENT_D = 1.75
PRICE_TL_PER_KG = {"PETG": 743.79, "PLA": 743.79}  # BOM row 16 (Fibromast PETG); PLA price not in the BOM, same assumed
PRINT = {"walls": 3, "top_bottom": 4, "infill": 0.20}  # default slicer profile for mounts and boxes

# Thickness limits (mm). Below FAIL a slicer drops or merges the feature; below WARN it prints but is weak.
WALL_FAIL, WALL_WARN = 0.45, 2 * NOZZLE  # in-plane walls: < 1 line fails, < 2 lines is weak
SKIN_FAIL, SKIN_WARN = 2 * LAYER, 3 * LAYER  # horizontal skins: < 2 layers fails, < 3 layers may leak
GAP_FAIL, GAP_WARN = 0.3, 0.6  # in-plane slots/clearances inside one part: < 0.3 fuses shut, < 0.6 may close

# ISO metric hardware (nominal) and printed-hole windows (printed holes come out ~0.1-0.2 mm small).
FASTENER_HOLES = [  # (name, d_min, d_max)
    ("M2 clearance", 2.2, 2.45),
    ("M3 pilot (self-tapping / tapped)", 2.45, 2.95),
    ("M3 clearance", 3.1, 3.7),
    ("M3 heat-set insert or M5 tap drill (4.2)", 3.9, 4.3),
    ("M4 clearance", 4.3, 4.8),
    ("M5 clearance", 5.3, 5.8),
    ("16 mm panel button", 16.0, 16.6),
]
M3_NUT_AF, M3_NUT_H = 5.5, 2.4  # ISO 4032
M3_HEAD_D = 5.5  # ISO 4762 socket head / ISO 7380 button head is 5.7


@dataclass
class PartRule:
    role: str
    material: str  # recommended
    why: str
    profile: dict = field(default_factory=dict)  # overrides of PRINT


# Material choice by what the part touches. Matched on the path (first hit wins). Parts not listed get
# the default rule and are flagged so the owner adds them.
RULES = [
    ("/coupon_", PartRule("test coupon", "PLA", "cheap printer test; same material as the cell it tests",
                                         {"walls": 4, "infill": 1.0})),
    ("/clamp_", PartRule("cell clamp", "PETG", "wet zone, under constant screw load (PLA creeps)",
                                        {"walls": 4, "infill": 1.0})),
    ("flow-cell/", PartRule("flow cell (water contact)", "PETG", "water contact 48 h+, natural/uncoloured; "
                                                                 "PLA only for the first coupons and soak test",
                            {"walls": 4, "infill": 1.0})),
    ("camera-holder/", PartRule("camera holder", "PLA", "dry, stiff (PLA E ~3.5 GPa > PETG ~2 GPa), indoor")),
    ("parts/stl/flow_cell_alt", PartRule("alternative flow cell (water contact)", "PETG",
                                         "water contact; natural/uncoloured", {"walls": 4, "infill": 1.0})),
    *[(f"parts/stl/{k}", PartRule("wet-zone part", "PETG", "touches water/tubing or sits in the leak tray"))
      for k in ("lid_", "probe_", "container_", "tube_clip", "pump_", "valve_")],
    *[(f"parts/stl/{k}", PartRule("dry part (camera, light, cabinet)", "PLA", "dry, indoor, stiffness matters more"))
      for k in ("esp32", "tablet_", "led_", "diffuser", "cab_", "scale_target")],
    ("assembly/", PartRule("device frame / tray parts", "PETG", "sits in or next to the leak tray (wet zone)")),
    ("enclosure/", PartRule("electronics enclosure", "PETG", "splash zone; clear PETG lid shows the LED matrix")),
]
DEFAULT_RULE = PartRule("unclassified", "PETG", "no rule yet: wet-zone parts PETG, dry stiff parts PLA")

SKIP_DIRS = {"v1-legacy", "FINAL_PRINT_PACKAGE"}
LEGACY = {"flow-cell/stl/flow_cell_d3.5.stl", "flow-cell/stl/flow_cell_d4.stl", "flow-cell/stl/flow_cell_d5.stl"}


def rule_for(rel: str) -> PartRule:
    for key, r in RULES:
        if key in rel:
            return r
    return DEFAULT_RULE


# ------------------------------------------------------------------------------------------- loading
def to_manifold(tm: trimesh.Trimesh) -> Manifold:
    mesh = Mesh(vert_properties=np.asarray(tm.vertices, dtype=np.float32),
                tri_verts=np.asarray(tm.faces, dtype=np.uint32))
    return Manifold(mesh)


def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts),
                           process=True)


def find_stls() -> list[Path]:
    out = []
    for p in sorted(HW.rglob("*.stl")):
        if SKIP_DIRS & set(p.parts):
            continue
        out.append(p)
    return out


# ------------------------------------------------------------------------------------------ layering
def layers(m: Manifold, z0: float = 0.0):
    top = m.bounding_box()[5]
    z = z0 + LAYER / 2
    while z < top:
        yield z, m.slice(z)
        z += LAYER


def reach(piece: CrossSection, support: CrossSection, cap=40.0) -> float:
    """Largest distance from a point of `piece` to the supported area below (binary search on offsets)."""
    if (piece - support.offset(cap)).area() > 1e-3:
        return cap
    lo, hi = 0.0, cap
    for _ in range(9):
        mid = (lo + hi) / 2
        if (piece - support.offset(mid)).area() > 1e-3:
            lo = mid
        else:
            hi = mid
    return hi


def layer_analysis(m: Manifold):
    """Floating islands and overhangs, as a slicer sees them (45 deg rule: one layer may step out by one layer)."""
    islands, hangs = [], []
    prev = None
    for z, cs in layers(m):
        if prev is not None and not cs.is_empty():
            for piece in cs.decompose():
                a = piece.area()
                if a < 0.05:
                    continue
                if (piece ^ prev).area() < 1e-4:
                    b = piece.bounds()
                    islands.append({"z": round(z, 2), "area": round(a, 2), "xy": [round(v, 1) for v in b]})
            hang = cs - prev.offset(LAYER)
            for piece in hang.decompose():
                a = piece.area()
                if a < 0.5:
                    continue
                r = reach(piece, prev)
                b = piece.bounds()
                hangs.append({"z": round(z, 2), "area": round(a, 1), "reach": round(r, 1),
                              "xy": [round(v, 1) for v in b]})
        prev = cs
    return islands, hangs


# ---------------------------------------------------------------------------------------- thickness
def thickness_map(tm: trimesh.Trimesh, m: Manifold):
    """Local thickness at sample points on every face: distance along the inward normal to the next surface.

    Returns rows (thickness, kind, x, y, z, area) with kind 'wall' (in-plane, set by nozzle lines) or
    'skin' (horizontal, set by layers)."""
    rows = []
    centers, normals, areas = tm.triangles_center, tm.face_normals, tm.area_faces
    tris = tm.triangles
    for i in range(len(centers)):
        if areas[i] < 1e-4:
            continue
        pts = [centers[i]]
        if areas[i] > 4.0:
            for k in range(3):
                pts.append(0.6 * tris[i][k] + 0.2 * tris[i][(k + 1) % 3] + 0.2 * tris[i][(k + 2) % 3])
        n = normals[i]
        kind = "skin" if abs(n[2]) > 0.7 else "wall"
        for p in pts:
            for sign, k in ((-1, kind), (1, "gap" if kind == "wall" else "vgap")):
                o = p + sign * n * 1e-3
                hits = m.ray_cast(list(map(float, o)), list(map(float, o + sign * n * 60.0)))
                hits = [h for h in hits if np.linalg.norm(np.asarray(h.position) - o) > 2e-3]
                if not hits:
                    continue
                t = float(np.linalg.norm(np.asarray(hits[0].position) - o)) + 1e-3
                hn = np.asarray(hits[0].normal, dtype=float)
                hn /= max(np.linalg.norm(hn), 1e-9)
                # opposite faces of a real wall are parallel; at a sharp edge (wedge) they meet at an angle
                if sign < 0 and float(np.dot(hn, n)) > -0.97:
                    k = "edge"
                rows.append((t, k, *map(float, p), float(areas[i]) / len(pts)))
    return rows


def thin_spots(rows, kind, limit, min_area=0.3):
    """Clusters (2 mm grid) whose thinnest min_area mm2 is thinner than `limit`, thinnest first.

    A cluster's value is the thickness at which its samples, thinnest first, add up to min_area: sharp
    edges and sliver faces (a few hundredths of a mm2) can't make a part look thin on their own."""
    cells = {}
    for t, k, x, y, z, a in rows:
        if k != kind:
            continue
        cells.setdefault((round(x / 2), round(y / 2), round(z / 2)), []).append((t, a, x, y, z))
    spots = []
    for samples in cells.values():
        samples.sort()
        acc = 0.0
        for t, a, x, y, z in samples:
            acc += a
            if acc >= min_area:
                break
        else:
            continue
        if t < limit:
            area = sum(s[1] for s in samples if s[0] < limit) if limit < 1e8 else acc
            spots.append([t, area, x, y, z])
    spots.sort(key=lambda c: c[0])
    return spots


# -------------------------------------------------------------------------------------------- holes
def polygon_area(poly):
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def corners(poly, min_turn_deg=10.0):
    """Number of real corners (direction changes above min_turn_deg); slicing splits edges into collinear bits."""
    e = np.roll(poly, -1, axis=0) - poly
    e = e[np.linalg.norm(e, axis=1) > 1e-6]
    ang = np.arctan2(e[:, 1], e[:, 0])
    turn = np.abs((np.diff(np.append(ang, ang[0])) + np.pi) % (2 * np.pi) - np.pi)
    return int(np.sum(turn > math.radians(min_turn_deg)))


def holes(m: Manifold, step=0.5):
    """Round and hexagonal holes found in horizontal slices (vertical holes only), deduplicated."""
    found = {}
    lo, hi = m.bounding_box()[2], m.bounding_box()[5]
    z = lo + step / 2
    while z < hi:
        for poly in m.slice(z).to_polygons():
            poly = np.asarray(poly)
            a = polygon_area(poly)
            if a >= 0 or len(poly) < 5:  # outer contours are counter-clockwise
                continue
            a = -a
            per = float(np.sum(np.linalg.norm(poly - np.roll(poly, 1, axis=0), axis=1)))
            circ = 4 * math.pi * a / per ** 2
            cx, cy = poly.mean(axis=0)
            if circ > 0.97:
                shape, size = "round", 2 * math.sqrt(a / math.pi)
            elif 0.88 < circ < 0.93 and corners(poly) == 6:
                shape, size = "hex", math.sqrt(2 * a / math.sqrt(3))
            else:
                continue
            if size > 30:
                continue
            key = (shape, round(cx / 0.5), round(cy / 0.5), round(size, 1))
            f = found.setdefault(key, {"shape": shape, "size": round(size, 2), "x": round(float(cx), 1),
                                       "y": round(float(cy), 1), "z0": z, "z1": z})
            f["z1"] = z
        z += step
    out = list(found.values())
    for h in out:
        h["depth"] = round(h["z1"] - h["z0"] + step, 1)
        h["z0"] = round(h["z0"] - step / 2, 1)
    return out


def classify_hole(h):
    if h["shape"] == "hex":
        af = h["size"]
        if 5.55 <= af <= 6.3:
            depth_ok = h["depth"] >= M3_NUT_H
            return f"M3 nut trap (AF {af} vs nut {M3_NUT_AF}: {af - M3_NUT_AF:+.2f})" + (
                "" if depth_ok else f", depth {h['depth']} < nut {M3_NUT_H}: nut stands proud")
        return f"hex AF {af}: no ISO M3 nut match"
    for name, a, b in FASTENER_HOLES:
        if a <= h["size"] <= b:
            return name
    return None


# --------------------------------------------------------------------------------------- orientation
ORIENTS = {"as exported": np.eye(3)}
for name, ax, ang in (("+90 X", [1, 0, 0], 90), ("-90 X", [1, 0, 0], -90), ("180 X", [1, 0, 0], 180),
                      ("+90 Y", [0, 1, 0], 90), ("-90 Y", [0, 1, 0], -90)):
    ORIENTS[name] = trimesh.transformations.rotation_matrix(math.radians(ang), ax)[:3, :3]


def orientation_score(tm: trimesh.Trimesh, R):
    v = tm.vertices @ R.T
    n = tm.face_normals @ R.T
    zmin = v[:, 2].min()
    fz = v[tm.faces][:, :, 2].min(axis=1) - zmin
    down = n[:, 2] < -math.cos(math.radians(45))
    on_bed = fz < 0.05
    hang = float(tm.area_faces[down & ~on_bed].sum())
    contact = float(tm.area_faces[(n[:, 2] < -0.999) & on_bed].sum())
    height = float(v[:, 2].max() - zmin)
    ext = v.max(axis=0) - v.min(axis=0)
    fits = ext[0] <= BED[0] and ext[1] <= BED[1] and ext[2] <= BED[2] or (
        ext[1] <= BED[0] and ext[0] <= BED[1] and ext[2] <= BED[2])
    return {"overhang_mm2": round(hang), "contact_mm2": round(contact), "height": round(height, 1), "fits": fits}


# ---------------------------------------------------------------------------------------- filament
def filament(volume_mm3, area_mm2, material, profile):
    p = {**PRINT, **profile}
    shell_t = max(p["walls"] * 0.45, p["top_bottom"] * LAYER)
    shell = min(volume_mm3, area_mm2 * shell_t)
    used = shell + p["infill"] * (volume_mm3 - shell)
    grams = used / 1000 * DENSITY[material]
    metres = used / (math.pi * (FILAMENT_D / 2) ** 2) / 1000
    return round(grams, 1), round(metres, 2), round(grams / 1000 * PRICE_TL_PER_KG[material], 1), p


# -------------------------------------------------------------------------------------------- parts
def audit_part(path: Path):
    rel = path.relative_to(HW).as_posix()
    raw = trimesh.load(path, process=False)
    tm = trimesh.load(path, process=True)
    res = {"file": rel, "blocking": [], "warn": [], "info": []}
    res["watertight"] = bool(tm.is_watertight)
    res["winding"] = bool(tm.is_winding_consistent)
    res["is_volume"] = bool(tm.is_volume)
    res["faces"] = len(raw.faces)
    if not (tm.is_watertight and tm.is_winding_consistent and tm.is_volume):
        res["blocking"].append("not a closed, consistently wound solid")
    m = to_manifold(tm)
    if m.is_empty():
        res["blocking"].append(f"manifold3d rejects the mesh ({m.status()})")
        return res
    bodies = m.decompose()
    res["bodies"] = len(bodies)
    if len(bodies) > 1:
        vols = sorted((round(b.volume(), 2) for b in bodies), reverse=True)
        res["blocking"].append(f"{len(bodies)} separate bodies (volumes {vols[:5]} mm3): prints as loose pieces")
    bb = np.asarray(m.bounding_box()).reshape(2, 3)
    size = bb[1] - bb[0]
    res["size"] = [round(float(s), 2) for s in size]
    res["zmin"] = round(float(bb[0][2]), 3)
    if abs(bb[0][2]) > 0.01:
        res["warn"].append(f"lowest point at z = {bb[0][2]:.3f}, not 0: slicers drop it onto the bed, but the "
                           "generator should export it on the bed like the other parts")
    fits = (size[0] <= BED[0] and size[1] <= BED[1]) or (size[1] <= BED[0] and size[0] <= BED[1])
    if not fits or size[2] > BED[2]:
        res["blocking"].append(f"{size.round(1).tolist()} mm does not fit a {BED} mm printer as exported")
    vol, area = m.volume(), m.surface_area()
    res["volume_cm3"] = round(vol / 1000, 2)

    first = m.slice(bb[0][2] + 0.1)
    contact = first.area()
    res["contact_mm2"] = round(contact, 1)
    fb = first.bounds() if not first.is_empty() else (0, 0, 0, 0)
    base_min = min(fb[2] - fb[0], fb[3] - fb[1])
    res["aspect"] = round(size[2] / max(base_min, 1e-6), 1)
    if contact < 25:
        res["warn"].append(f"first layer only {contact:.0f} mm2: use a brim")
    if res["aspect"] > 5:
        res["warn"].append(f"height / narrowest footprint = {res['aspect']}: tall and slim, use a brim and slow outer walls")

    islands, hangs = layer_analysis(m)
    res["islands"] = islands
    res["hangs"] = hangs
    if islands:
        zs = sorted({i["z"] for i in islands})
        res["warn"].append(f"{len(islands)} floating layer pieces (printed in mid-air) from z = {zs[0]} mm: "
                           "needs support there or a different orientation")
    long_reach = [h for h in hangs if h["reach"] > 5.0]
    if long_reach:
        w = max(long_reach, key=lambda h: h["reach"])
        res["warn"].append(f"unsupported reach up to {w['reach']} mm at z = {w['z']} (x {w['xy'][0]}..{w['xy'][2]}, "
                           f"y {w['xy'][1]}..{w['xy'][3]}): a bridge of up to {2 * w['reach']:.0f} mm or a cantilever; "
                           "> 10 mm cantilever needs support")

    rows = thickness_map(tm, m)
    for kind, fail, warn in (("wall", WALL_FAIL, WALL_WARN), ("skin", SKIN_FAIL, SKIN_WARN),
                             ("gap", GAP_FAIL, GAP_WARN)):
        allc = thin_spots(rows, kind, 1e9)
        res[f"min_{kind}"] = round(allc[0][0], 2) if allc else None
        bad = thin_spots(rows, kind, fail)
        weak = thin_spots(rows, kind, warn)
        res[f"thin_{kind}"] = [[round(c[0], 2), round(c[1], 1), round(c[2], 1), round(c[3], 1), round(c[4], 1)]
                               for c in weak[:6]]
        if bad:
            c = bad[0]
            if kind == "gap":
                res["warn"].append(f"slit {c[0]:.2f} mm wide at ({c[2]:.1f}, {c[3]:.1f}, {c[4]:.1f}): prints fused shut "
                                   "(harmless if the two features are meant to merge, otherwise widen it)")
            else:
                res["blocking"].append(f"{kind} {c[0]:.2f} mm < {fail} mm over {c[1]:.1f} mm2 at "
                                       f"({c[2]:.1f}, {c[3]:.1f}, {c[4]:.1f}): the slicer may drop it")
        elif weak:
            c = weak[0]
            res["warn"].append(f"{len(weak)} thin {kind} area(s) under {warn:.1f} mm, thinnest {c[0]:.2f} mm at "
                               f"({c[2]:.1f}, {c[3]:.1f}, {c[4]:.1f})")

    sharp = thin_spots(rows, "edge", WALL_FAIL, min_area=1.0)
    if sharp:
        c = sharp[0]
        res["warn"].append(f"{len(sharp)} sharp edge(s) thinner than {WALL_FAIL} mm (wedge, not a wall), e.g. at "
                           f"({c[2]:.1f}, {c[3]:.1f}, {c[4]:.1f}): prints rounded/fragile; round or blunt it if it carries load")

    hl = holes(m)
    res["holes"] = []
    for h in hl:
        h["fits"] = classify_hole(h)
        res["holes"].append(h)

    scores = {k: orientation_score(tm, R) for k, R in ORIENTS.items()}
    res["orient"] = scores
    cur = scores["as exported"]
    best = min((k for k in scores if scores[k]["fits"]), key=lambda k: (scores[k]["overhang_mm2"], -scores[k]["contact_mm2"]),
               default="as exported")
    if best != "as exported" and scores[best]["overhang_mm2"] < 0.5 * cur["overhang_mm2"] - 50 \
            and scores[best]["contact_mm2"] >= 0.5 * cur["contact_mm2"]:
        res["info"].append(f"orientation '{best}' halves the overhang ({cur['overhang_mm2']} -> "
                           f"{scores[best]['overhang_mm2']} mm2); check function (layer direction vs load) first")

    rule = rule_for(rel)
    res["role"], res["material"], res["why"] = rule.role, rule.material, rule.why
    if rule is DEFAULT_RULE:
        res["warn"].append("no material/role rule for this file: add it to RULES in mech_audit.py")
    g, mtr, tl, prof = filament(vol, area, rule.material, rule.profile)
    res["filament"] = {"g": g, "m": mtr, "tl": tl, "profile": prof,
                       "solid_g": round(vol / 1000 * DENSITY[rule.material], 1)}
    res["legacy"] = rel in LEGACY
    return res


# ---------------------------------------------------------------------------------------- assemblies
def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def zcyl(d, h, x, y, z):
    return Manifold.cylinder(h, d / 2, d / 2, circular_segments=32).translate([x, y, z])


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    return Manifold.cube([sx, sy, sz]).translate([x - sx / 2, y - sy / 2, z])


@dataclass
class Assembly:
    name: str
    parts: dict  # name -> Manifold (placed)
    allowed_contact: set = field(default_factory=set)  # frozenset({a, b}) pairs that are meant to touch / press
    fasteners: list = field(default_factory=list)  # dicts: name, d, length, head (xyz), dir (xyz), nut (bool)
    min_gap: float = 0.2  # warn below this between parts that are not meant to touch
    notes: list = field(default_factory=list)
    worst_case: bool = False  # a tolerance corner: findings are warnings (they need a measurement), not blocking
    stacked: bool = False  # no contact list (GLB): parts resting on each other are normal, don't warn on touching


# Flexible things drawn as swept solids: an overlap with them is a routing question, not a collision of parts.
SOFT = ("tubing", "tube", "hose", "cable", "wire", "water")


def builtin_assemblies(slide_t=1.1):
    """Placed parts from the generators themselves (the STL files are checked against them with --regen).

    Nominal glass (1.1 mm, both slides) and one tolerance corner: thin bottom slide (1.0) + thick top (1.2)."""
    out = []
    fc = load_module(HW / "flow-cell" / "flow_cell.py", "flow_cell_a")
    ch = load_module(HW / "camera-holder" / "camera_holder.py", "camera_holder_a")
    cases = [(4.0, 1.1, slide_t, False), (5.0, 1.1, slide_t, False), (4.0, 1.0, 1.2, True), (5.0, 1.0, 1.2, True)]
    for depth, bottom_t, slide_t, worst in cases:
        p = ch.Params(cell_depth=depth, glass_t=bottom_t)
        c = p.cell()
        z0 = p.cell_z0
        cell = fc.build(c).translate([0, 0, z0])
        bottom = box(c.slide_l, c.slide_w, p.glass_t, z=p.base_t)
        pocket_floor = z0 + c.chamber_depth
        # top slide sits on the pocket floor (cord compressed); measured thickness unknown -> slide_t
        top = box(c.slide_l, c.slide_w, slide_t, z=pocket_floor)  # cord fully squeezed (upper bound for the clamp)
        clamp = fc.build_clamp(c).translate([0, 0, z0 + c.thickness])
        nominal = ch.Params(cell_depth=depth)  # the holder is printed once, for the nominal 1.1 mm bottom slide
        base = ch.build_base(nominal)
        car = ch.build_carriage(nominal)
        lo, hi = p.distance_range()
        parts = {"holder_base": base, "bottom_glass": bottom, f"cell_d{depth:g}": cell, "top_glass": top,
                 f"clamp_d{depth:g}": clamp, "carriage_low": car.translate([0, 0, p.object_z + lo]),
                 "carriage_high": car.translate([0, 0, p.object_z + hi])}
        allowed = {frozenset(s) for s in (("holder_base", "bottom_glass"), ("bottom_glass", f"cell_d{depth:g}"),
                                          (f"cell_d{depth:g}", "top_glass"), (f"cell_d{depth:g}", f"clamp_d{depth:g}"),
                                          ("top_glass", f"clamp_d{depth:g}"), ("carriage_low", "holder_base"),
                                          ("carriage_high", "holder_base"), ("carriage_low", "carriage_high"))}
        fasteners = []
        for x, y in fc.ear_positions(c):
            fasteners.append({"name": f"clamp screw ({x:+.0f},{y:+.1f})", "d": 3.0, "length": c.screw_len,
                              "head": [x, y, z0 + c.thickness + c.clamp_t], "dir": [0, 0, -1], "nut": True,
                              "nut_z": [z0 + c.nut_depth - M3_NUT_H, z0 + c.nut_depth]})
        title = f"Flow cell v2 d{depth:g} on the camera holder (bottom slide {bottom_t}, top slide {slide_t} mm)"
        out.append(Assembly(title + (", tolerance corner" if worst else ""), parts, allowed, fasteners,
                            notes=["carriage shown at both ends of its travel"], worst_case=worst))
    en = load_module(HW / "enclosure" / "enclosure.py", "enclosure_a")
    ep = en.Params()
    ebase, elid = en.build_base(ep), en.build_lid(ep)
    lid_screws = [{"name": f"lid screw ({x:.1f},{y:.1f})", "d": 3.0, "length": 10.0,
                   "head": [x, y, ep.wall_top + ep.lid_t], "dir": [0, 0, -1]} for x, y in ep.pillars]
    board = []
    for bx, by in en.BOARD_HOLES:  # UNO Q fixing screws: M3 x 6 through a 1.6 mm board into the standoff
        x, y = ep.board_point(bx, by)
        board.append({"name": f"UNO Q screw ({x:.1f},{y:.1f})", "d": 3.0, "length": 6.0,
                      "head": [x, y, ep.standoff_h + ep.pcb_t], "dir": [0, 0, -1]})
    pcb = Manifold.cube([en.BOARD_W, en.BOARD_D, ep.pcb_t]).translate([ep.board_x, ep.board_y, ep.standoff_h])
    for bx, by in en.BOARD_HOLES:
        x, y = ep.board_point(bx, by)
        pcb -= zcyl(3.2, ep.pcb_t + 0.1, x, y, ep.standoff_h - 0.05)
    out.append(Assembly("Electronics enclosure, lid closed", {"enclosure_base": ebase, "enclosure_lid": elid,
                                                             "uno_q_pcb": pcb},
                        {frozenset(("enclosure_base", "enclosure_lid")), frozenset(("enclosure_base", "uno_q_pcb"))},
                        lid_screws + board, notes=["UNO Q as a bare 1.6 mm board outline (components not modelled)"]))
    return out


def assembly_from_json(path: Path) -> Assembly:
    """{"name": .., "parts": [{"name", "stl", "matrix" (4x4) | "translate" + "rotate_deg"}],
        "allowed_contact": [[a, b], ...], "fasteners": [{"name","d","length","head","dir","nut"}], "min_gap": 0.2}"""
    spec = json.loads(path.read_text(encoding="utf-8"))
    parts = {}
    for p in spec["parts"]:
        tm = trimesh.load(path.parent / p["stl"], process=True)
        if "matrix" in p:
            M = np.asarray(p["matrix"], dtype=float)
        else:
            M = np.eye(4)
            rx, ry, rz = p.get("rotate_deg", [0, 0, 0])
            for ang, ax in ((rx, [1, 0, 0]), (ry, [0, 1, 0]), (rz, [0, 0, 1])):
                if ang:
                    M = trimesh.transformations.rotation_matrix(math.radians(ang), ax) @ M
            M[:3, 3] += p.get("translate", [0, 0, 0])
        tm.apply_transform(M)
        parts[p["name"]] = to_manifold(tm)
    return Assembly(spec.get("name", path.stem), parts, {frozenset(x) for x in spec.get("allowed_contact", [])},
                    spec.get("fasteners", []), spec.get("min_gap", 0.2))


def assembly_from_glb(path: Path) -> Assembly:
    scene = trimesh.load(path, force="scene")
    parts = {}
    for node in scene.graph.nodes_geometry:
        M, gname = scene.graph[node]
        tm = scene.geometry[gname].copy()
        tm.apply_transform(M)
        m = to_manifold(tm)
        if m.is_empty():
            print(f"  (skipped {node}: not a closed solid)", file=sys.stderr)
            continue
        parts[str(node)] = m
    return Assembly(path.stem, parts, stacked=True,
                    notes=["GLB scene: no contact list, so touching parts are listed in the table but not warned; "
                           "overlaps with tubing/cables/water are routing checks (warnings), rigid overlaps are blocking"])


def check_fastener(a: Assembly, f):
    head = np.asarray(f["head"], float)
    d = np.asarray(f["dir"], float)
    d /= np.linalg.norm(d)
    L = f["length"]
    r = f["d"] / 2
    # sample the screw axis and a ring at 0.9 r: which part's plastic is around the screw, and where
    segs = {}
    for name, m in a.parts.items():
        hits = m.ray_cast(list(map(float, head - d * 0.01)), list(map(float, head + d * (L + 20))))
        if not hits:
            continue
        ts = sorted(float(np.dot(np.asarray(h.position) - head, d)) for h in hits)
        if len(ts) % 2:  # ray ends inside the part
            ts.append(L + 20)
        # pair entries/exits (ray starts outside every part)
        for i in range(0, len(ts) - 1, 2):
            segs.setdefault(name, []).append((round(ts[i], 2), round(ts[i + 1], 2)))
    # a clearance hole means the axis itself is in air: look on a ring just inside the screw's radius instead
    ring = {}
    perp = np.cross(d, [1, 0, 0] if abs(d[0]) < 0.9 else [0, 1, 0])
    perp /= np.linalg.norm(perp)
    for name, m in a.parts.items():
        o = head + perp * (r + 0.3)
        hits = m.ray_cast(list(map(float, o - d * 0.01)), list(map(float, o + d * (L + 20))))
        ts = sorted(float(np.dot(np.asarray(h.position) - o, d)) for h in hits)
        if len(ts) % 2:
            ts.append(L + 20)
        for i in range(0, len(ts) - 1, 2):
            ring.setdefault(name, []).append((round(ts[i], 2), round(ts[i + 1], 2)))
    stack = sorted(((s, e, n) for n, ss in ring.items() for s, e in ss if s < L + 0.01), key=lambda t: t[0])
    tip_in = [(n, s, e) for n, ss in segs.items() for s, e in ss if s < L - 0.05]
    text = f"{f['name']}: M{f['d']:g} x {L:g}; material around the shank: " + ", ".join(
        f"{n} {s:.1f}-{min(e, L):.1f}" for s, e, n in stack) if stack else f"{f['name']}: nothing around the screw"
    problems = []
    if tip_in:
        problems.append("screw axis passes through solid plastic of " + ", ".join(
            f"{n} at {s:.1f}-{e:.1f} mm" for n, s, e in tip_in) + " (no hole there: interference or a pilot hole)")
    if f.get("nut"):
        nz = f.get("nut_z")
        if nz:
            # engagement = length of nut traversed by the screw
            zt = head[2] + d[2] * L
            lo_, hi_ = nz
            eng = max(0.0, min(hi_, max(head[2], zt)) - max(lo_, min(head[2], zt)))
            eng = min(eng, M3_NUT_H)
            text += f"; nut engagement {eng:.1f} of {M3_NUT_H} mm, tip at z = {zt:.2f}"
            if eng < 0.8 * M3_NUT_H:
                problems.append(f"only {eng:.1f} mm of the nut is threaded")
            if zt < min(p.bounding_box()[2] for p in a.parts.values()) - 1e-3:
                problems.append("screw tip below the lowest part (sticks out under the assembly)")
    return text, problems


def audit_assembly(a: Assembly):
    names = list(a.parts)
    pairs, blocking, warn = [], [], []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            n1, n2 = names[i], names[j]
            m1, m2 = a.parts[n1], a.parts[n2]
            if m1.is_empty() or m2.is_empty():
                continue
            vol = (m1 ^ m2).volume()
            gap = m1.min_gap(m2, 5.0)
            allowed = frozenset((n1, n2)) in a.allowed_contact
            pairs.append((n1, n2, round(vol, 3), round(gap, 3), allowed))
            soft = any(k in (n1 + n2).lower() for k in SOFT)
            if vol > 1.0 and not allowed and soft:
                bbx = [round(v) for v in (m1 ^ m2).bounding_box()]
                warn.append(f"routing: {n1} passes through {n2} ({vol:.0f} mm3, x {bbx[0]}..{bbx[3]}, "
                            f"y {bbx[1]}..{bbx[4]}, z {bbx[2]}..{bbx[5]}): fine at a port, opening or in the water; "
                            "otherwise re-route")
            elif vol > 0.01 and not allowed and not soft:
                bbx = [round(v, 1) for v in (m1 ^ m2).bounding_box()]
                blocking.append(f"{n1} and {n2} overlap by {vol:.2f} mm3 (x {bbx[0]}..{bbx[3]}, y {bbx[1]}..{bbx[4]}, "
                                f"z {bbx[2]}..{bbx[5]})")
            elif vol > 0.5 and allowed:
                if "glass" in n1 + n2:
                    bbx = (m1 ^ m2).bounding_box()
                    warn.append(f"{n1} and {n2} overlap by {vol:.2f} mm3 ({bbx[5] - bbx[2]:.2f} mm deep): the glass is "
                                "thicker than its seat, so it, not the plastic, takes the clamp/screw load")
                else:
                    warn.append(f"{n1} and {n2} (meant to touch) overlap by {vol:.2f} mm3: press fit or model error")
            elif gap < a.min_gap and vol <= 0.01 and not allowed and not (a.stacked and gap <= 1e-3) and not soft:
                warn.append(f"{n1} and {n2}: " + (f"only {gap:.2f} mm apart" if gap > 1e-3 else "touching") +
                            f" (not meant to touch; want >= {a.min_gap} mm)")
    fast = []
    for f in a.fasteners:
        text, probs = check_fastener(a, f)
        fast.append(text)
        blocking += [f"{f['name']}: {p}" for p in probs]
    if a.worst_case:
        warn = [f"tolerance corner: {b}" for b in blocking] + warn
        blocking = []
    return {"name": a.name, "pairs": pairs, "blocking": blocking, "warn": warn, "fasteners": fast, "notes": a.notes}


# ------------------------------------------------------------------------------------------- optics
def camera_geometry():
    """Field of view vs the holder's travel. Camera lenses are unknown (#51): scan plausible HFOVs."""
    ch = load_module(HW / "camera-holder" / "camera_holder.py", "camera_holder_o")
    p = ch.Params()
    lo, hi = p.distance_range()
    field = 48.0  # chamber 40 mm + 4 mm margin each side
    lines = [f"Holder travel: scale {lo:.0f}-{hi:.0f} mm = chamber mid-depth to the **underside** of the camera plate. "
             f"A lens sitting on top of the {p.arm_t:g} mm plate is {p.arm_t:g} mm (+ adapter) further away: "
             f"lens distance ≥ {lo + p.arm_t:.0f} mm.\n",
             "| HFOV | lens distance for a 48 mm field | scale reading (lens on the plate) | in range | "
             "field at the lowest setting | px/mm at 1280 px |",
             "|---|---|---|---|---|---|"]
    for hfov in (40, 50, 60, 66, 70, 80, 100, 120):
        dd = field / (2 * math.tan(math.radians(hfov / 2)))
        reading = dd - p.arm_t
        ok = lo <= reading <= hi
        fmin = 2 * (lo + p.arm_t) * math.tan(math.radians(hfov / 2))
        lines.append(f"| {hfov}° | {dd:.0f} mm | {reading:.0f} mm | {'yes' if ok else '**no**: closer than the holder allows'} | "
                     f"{fmin:.0f} mm | {1280 / max(field, fmin):.0f} |")
    vign = 2 * math.degrees(math.atan((p.plate_window_d / 2) / p.arm_t))
    lines.append(f"\nWindow Ø{p.plate_window_d:g} mm in a {p.arm_t:g} mm plate: a lens sitting on the plate sees through "
                 f"it up to **{vign:.0f}° full angle** (diagonal). Lenses wider than that (e.g. 120°/160° fisheye "
                 "OV5640 modules) are clipped by the window edge unless the lens sits inside the window.")
    lines.append("For a 66° lens (a common ESP32-CAM default, **not confirmed for the planned module**) the lens must be "
                 f"{field / (2 * math.tan(math.radians(33))):.0f} mm away, inside the holder's travel, but it must also "
                 "focus that close: fixed-focus modules usually need their lens turned. Tablet cameras that can't focus "
                 "closer than 80-120 mm see a 100-150 mm field: 7-10 px/mm at 1280 px, an adult D. magna (~3 mm) "
                 "spans ~25 px. Decide after the focus test (#51, #53).")
    return lines


# ---------------------------------------------------------------------------------------- regenerate
GENERATORS = [  # (script, args, folder its --out tree mirrors)
    ("flow-cell/flow_cell.py", [], "flow-cell/stl/v2"),
    ("flow-cell/flow_cell.py", ["--v1"], "flow-cell/stl"),
    ("flow-cell/flow_cell.py", ["--slide", "76x26"], "flow-cell/stl/v2"),
    ("camera-holder/camera_holder.py", [], "camera-holder/stl"),
    ("camera-holder/camera_holder.py", ["--slide", "76x26"], "camera-holder/stl"),
    ("enclosure/enclosure.py", [], "enclosure/stl"),
    ("parts/parts.py", [], "parts"),
]


def regen_compare():
    """Rebuild every STL with its generator into a temp folder and compare volume and bounds with the repo."""
    rows = []
    for script, args, folder in GENERATORS:
        if not (HW / script).exists():
            continue
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, str(HW / script), *args, "--out", tmp], capture_output=True, text=True)
            if r.returncode != 0:
                rows.append((script + " " + " ".join(args), "generator failed", r.stderr.strip()[-300:]))
                continue
            for new in sorted(Path(tmp).rglob("*.stl")):
                rel = new.relative_to(tmp)
                old = HW / folder / rel
                if not old.exists():
                    rows.append((f"{folder}/{rel.as_posix()}", "NOT IN THE REPO (generator makes it, nobody committed it)", ""))
                    continue
                a, b = trimesh.load(old), trimesh.load(new)
                dv = abs(a.volume - b.volume)
                db = float(np.abs(a.bounds - b.bounds).max())
                status = "same" if dv < 0.5 and db < 0.01 else f"DIFFERS (dV {dv:.1f} mm3, bounds {db:.2f} mm)"
                rows.append((f"{folder}/{rel.as_posix()}", status, ""))
    return rows


# ----------------------------------------------------------------------------------------- reporting
def fmt_part(r, out):
    name = r["file"]
    tag = " (v1, superseded by v2)" if r.get("legacy") else ""
    out.append(f"### `{name}`{tag}\n")
    if "size" not in r:
        out.append("- **BLOCKING:** " + "; ".join(r["blocking"]) + "\n")
        return
    f = r["filament"]
    ok = "yes" if r["watertight"] and r["winding"] and r["is_volume"] else "**NO**"
    out.append(f"- Role: {r['role']}. Material: **{r['material']}** ({r['why']}).")
    out.append(f"- Closed solid: {ok}; bodies: {r['bodies']}; size {r['size'][0]} x {r['size'][1]} x {r['size'][2]} mm; "
               f"{r['volume_cm3']} cm3; first layer {r['contact_mm2']} mm2.")
    out.append(f"- Thinnest wall {r['min_wall']} mm, thinnest skin {r['min_skin']} mm, narrowest in-plane gap/slot "
               f"{r['min_gap']} mm (rays from every face; spots under 0.3 mm2 ignored).")
    if r["holes"]:
        hs = {}
        for h in r["holes"]:
            key = (h["shape"], h["size"], h["fits"])
            hs.setdefault(key, []).append(h)
        txt = []
        for (shape, size, fits), lst in sorted(hs.items(), key=lambda kv: kv[0][1]):
            label = "Ø" if shape == "round" else "hex AF "
            txt.append(f"{len(lst)} × {label}{size} ({fits or 'not a fastener size'}, depth {lst[0]['depth']})")
        out.append("- Vertical holes: " + "; ".join(txt) + ".")
    out.append(f"- Filament ({r['material']}, {f['profile']['walls']} walls, {int(f['profile']['infill'] * 100)} % infill): "
               f"≈ {f['g']} g, {f['m']} m, ≈ {f['tl']} TL (solid {f['solid_g']} g).")
    for b in r["blocking"]:
        out.append(f"- ❌ **BLOCKING:** {b}")
    for w in r["warn"]:
        out.append(f"- ⚠️ {w}")
    for i in r["info"]:
        out.append(f"- ℹ️ {i}")
    out.append("")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strict", action="store_true", help="exit 1 on a blocking finding")
    ap.add_argument("--out", type=Path, help="write the Markdown report here")
    ap.add_argument("--json", type=Path, help="write the raw results as JSON")
    ap.add_argument("--assembly", type=Path, action="append", default=[], help="GLB scene or JSON manifest")
    ap.add_argument("--no-builtin", action="store_true", help="skip the assemblies built from the generators")
    ap.add_argument("--regen", action="store_true", help="rebuild with the generators and compare with the repo")
    ap.add_argument("--only", help="audit only STL paths containing this text")
    ap.add_argument("--bed", default="220x220x250")
    ap.add_argument("--slide-t", type=float, default=1.1, help="top slide thickness for the assembly check")
    args = ap.parse_args()
    global BED
    BED = tuple(float(v) for v in args.bed.lower().split("x"))

    out = ["# Mechanical audit (generated by `hardware/audit/mech_audit.py`)\n",
           f"Printer assumed {BED[0]:g} × {BED[1]:g} × {BED[2]:g} mm, {LAYER} mm layers, {NOZZLE} mm nozzle. "
           "Geometry only: nothing here was printed, assembled or wetted.\n",
           "## Parts\n"]
    results, blocking = [], []
    total = {}
    for path in find_stls():
        rel = path.relative_to(HW).as_posix()
        if args.only and args.only not in rel:
            continue
        print(f"auditing {rel}", file=sys.stderr)
        r = audit_part(path)
        results.append(r)
        fmt_part(r, out)
        blocking += [f"{r['file']}: {b}" for b in r["blocking"]]
        if "filament" in r and not r.get("legacy") and "slide_76x26" not in rel:
            t = total.setdefault(r["material"], [0.0, 0.0])
            t[0] += r["filament"]["g"]
            t[1] += r["filament"]["tl"]

    out.append("## Filament, one of each current part (75 × 25 slide set, without v1 and 76 × 26 copies)\n")
    for mat, (g, tl) in total.items():
        out.append(f"- {mat}: ≈ {g:.0f} g, ≈ {tl:.0f} TL at {PRICE_TL_PER_KG[mat]} TL/kg")
    out.append("")

    assemblies = [] if args.no_builtin else builtin_assemblies(args.slide_t)
    for p in args.assembly:
        assemblies.append(assembly_from_glb(p) if p.suffix.lower() in (".glb", ".gltf") else assembly_from_json(p))
    if assemblies:
        out.append("## Assemblies: interference, gaps, screws\n")
    asm_results = []
    for a in assemblies:
        print(f"assembly {a.name}", file=sys.stderr)
        r = audit_assembly(a)
        asm_results.append(r)
        out.append(f"### {r['name']}\n")
        for n in r["notes"]:
            out.append(f"- {n}")
        out.append("\n| part A | part B | overlap mm3 | min gap mm | meant to touch |\n|---|---|---|---|---|")
        for n1, n2, vol, gap, allowed in r["pairs"]:
            if gap >= 5.0 and vol == 0:
                continue
            out.append(f"| {n1} | {n2} | {vol} | {gap} | {'yes' if allowed else ''} |")
        out.append("\n(pairs more than 5 mm apart are left out)\n")
        for t in r["fasteners"]:
            out.append(f"- {t}")
        for b in r["blocking"]:
            out.append(f"- ❌ **BLOCKING:** {b}")
        for w in r["warn"]:
            out.append(f"- ⚠️ {w}")
        out.append("")
        blocking += [f"{a.name}: {b}" for b in r["blocking"]]

    out.append("## Camera geometry (camera holder)\n")
    out += camera_geometry()
    out.append("")

    if args.regen:
        out.append("## Generator vs committed STL\n")
        for f, status, err in regen_compare():
            out.append(f"- `{f}`: {status} {err}")
            if status != "same":
                blocking.append(f"{f}: {status}")
        out.append("")

    out.append("## Blocking findings\n")
    out += [f"- {b}" for b in blocking] or ["- none"]
    text = "\n".join(out) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1254 cannot print the report's symbols
        print(text)
    if args.json:
        args.json.write_text(json.dumps({"parts": results, "assemblies": asm_results}, indent=1, default=str),
                             encoding="utf-8")
    return 1 if args.strict and blocking else 0


if __name__ == "__main__":
    sys.exit(main())
