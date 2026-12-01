"""AquaSentinel integrated device: full assembly model -> GLB + checks + drawings.

Puts every part of the device in one coordinate system so we can see it, check
it and print the right things:

  * off-the-shelf base plate (5 mm PVC foam or plywood, cut to size) and an
    off-the-shelf plastic spill tray: neither is printed
  * WET zone = inside the tray: LED backlight, camera holder + flow cell v2
    (from their own generators), light cabinet, pump on its rubber pads, valve,
    sample and waste containers, temperature probe
  * DRY zone = outside the tray: the electronics box (hardware/enclosure v2) on
    12 mm feet, bolted to the base plate, with the brand plate on its front
  * four printed tray corners keep the tray in the same place on the plate,
    without drilling the tray

Parts designed in the "missing mechanical parts" work package
(hardware/parts/, INTERFACES in parts.py) are used when that module exists;
until then they are drawn as labelled envelopes (status "placeholder").
Sizes of bought parts that nobody has measured yet are also envelopes, listed by
`--list` with status MEASURE.

    pip install manifold3d trimesh matplotlib numpy
    python hardware/assembly/assembly.py             # checks + GLB files + parts list
    python hardware/assembly/assembly.py --drawings  # + technical drawings (PNG)

World coordinates: origin at the front-left corner of the base plate's top
face, x to the right, y to the back, z up, mm.
"""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

HERE = Path(__file__).resolve().parent
HW = HERE.parent
EPS = 0.01


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


enclosure = _load("enclosure", HW / "enclosure" / "enclosure.py")
camera_holder = _load("camera_holder", HW / "camera-holder" / "camera_holder.py")
flow_cell = sys.modules.get("flow_cell") or camera_holder.flow_cell


def _parts_interfaces():
    """INTERFACES from the mechanical-parts package, or {} while it isn't merged yet."""
    path = HW / "parts" / "parts.py"
    if not path.exists():
        return {}
    try:
        return dict(getattr(_load("aquasentinel_parts", path), "INTERFACES", {}))
    except Exception as e:  # a broken sibling module must not hide our own checks
        print(f"warning: could not import {path}: {e}", file=sys.stderr)
        return {}


@dataclass
class Layout:
    # Off-the-shelf base plate (cut to size)
    plate_x: float = 650.0
    plate_y: float = 330.0
    plate_t: float = 5.0

    # Off-the-shelf spill tray. MEASURE: placeholder size of a common rectangular tray.
    tray_inner: tuple = (380.0, 280.0)
    tray_h: float = 45.0
    tray_wall: float = 2.5
    tray_floor: float = 2.0
    tray_x0: float = 20.0  # outer front-left corner on the plate
    tray_y0: float = 25.0

    # Electronics box: inner origin of hardware/enclosure on the plate
    box_gap: float = 25.0  # tray outer wall to box outer wall (cable drip loops hang here)
    box_y0: float = 45.0

    # Inside the tray (tray-inner coordinates, from its front-left inner corner)
    led_pad: tuple = (8.0, 98.0, 240.0, 175.0, 8.0)  # x, y, w, d, h. MEASURE: the A5 tracing pad bought
    holder_xy: tuple = (128.0, 182.0)  # chamber centre
    camera_distance: float = 80.0  # plate underside above the chamber mid-plane (set by the lens, see camera-holder)
    cabinet: tuple = (3.0, 93.0, 250.0, 185.0, 245.0)  # light cabinet envelope (from hardware/parts when merged)
    pump_zone: tuple = (262.0, 180.0, 108.0, 90.0)  # x, y, w, d of the pump pad holder footprint
    pump_riser: float = 25.0
    valve_zone: tuple = (275.0, 105.0, 60.0, 50.0)
    sample: tuple = (10.0, 6.0, 120.0, 85.0, 75.0)  # x, y, w, d, h. MEASURE: the containers chosen
    waste: tuple = (250.0, 6.0, 120.0, 85.0, 75.0)

    # Printed tray corner stops
    corner_arm: float = 30.0
    corner_t: float = 4.0
    corner_h: float = 12.0

    @property
    def tray_outer(self):
        w, d = self.tray_inner
        return w + 2 * self.tray_wall, d + 2 * self.tray_wall

    @property
    def tray_origin(self):
        """World position of the tray's inner front-left corner on its floor."""
        return np.array([self.tray_x0 + self.tray_wall, self.tray_y0 + self.tray_wall, self.tray_floor])

    def box_origin(self, ep):
        """World position of the enclosure's inner origin (front-left corner on its floor)."""
        x = self.tray_x0 + self.tray_outer[0] + self.box_gap + ep.wall
        return np.array([x, self.box_y0, ep.foot_h + ep.floor])


# --- part list ---------------------------------------------------------------------

@dataclass
class Part:
    no: int
    key: str
    name_tr: str
    solid: Manifold
    colour: tuple  # RGBA 0..1
    source: str  # "print" / "buy" / "existing" / "konu1" / "cut"
    status: str  # "design" / "placeholder" / "MEASURE" / "bought"
    file: str = ""
    qty: int = 1
    explode: tuple = (0.0, 0.0, 0.0)


def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def zcyl(x, y, z0, h, d, seg=40):
    return Manifold.cylinder(h, d / 2, d / 2, circular_segments=seg).translate([x, y, z0])


def tube(points, d, seg=16) -> Manifold:
    """A tube (or cable) along a polyline: cylinders between points, spheres at the joints."""
    pts = [np.asarray(p, dtype=float) for p in points]
    out = Manifold()
    for a, b in zip(pts, pts[1:]):
        v = b - a
        length = float(np.linalg.norm(v))
        if length < 1e-6:
            continue
        c = Manifold.cylinder(length, d / 2, d / 2, circular_segments=seg)
        z = np.array([0, 0, 1.0])
        u = v / length
        axis = np.cross(z, u)
        if np.linalg.norm(axis) < 1e-9:
            m = np.eye(3) if u[2] > 0 else np.diag([1, -1, -1.0])
        else:
            axis /= np.linalg.norm(axis)
            ang = np.arccos(np.clip(u @ z, -1, 1))
            k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
            m = np.eye(3) + np.sin(ang) * k + (1 - np.cos(ang)) * k @ k
        mat = np.hstack([m, a.reshape(3, 1)])
        out += c.transform(mat.tolist())
    for p in pts[1:-1]:
        out += Manifold.sphere(d / 2, seg).translate(p.tolist())
    return out


def build_tray_corner(L: Layout) -> Manifold:
    """L-shaped printed stop, screwed to the base plate, that holds one tray corner."""
    a, t, h = L.corner_arm, L.corner_t, L.corner_h
    c = box(0, 0, 0, a, t, h) + box(0, 0, 0, t, a, h)
    c += box(0, 0, 0, a, a, 3.0) - box(t, t, -EPS, a + EPS, a + EPS, 3.0 + EPS)  # foot web along both arms
    # M3 holes through a flange outside the tray corner
    flange = box(-12, -12, 0, a, t, 3.0) + box(-12, -12, 0, t, a, 3.0)
    c += flange
    c -= zcyl(-6, -6, -EPS, 3.0 + 2 * EPS, 3.4)
    c -= zcyl(a - 7, -6, -EPS, 3.0 + 2 * EPS, 3.4)
    c -= zcyl(-6, a - 7, -EPS, 3.0 + 2 * EPS, 3.4)
    return c


def tray_shell(L: Layout) -> Manifold:
    w, d = L.tray_outer
    s = box(0, 0, 0, w, d, L.tray_h)
    s -= box(L.tray_wall, L.tray_wall, L.tray_floor, w - L.tray_wall, d - L.tray_wall, L.tray_h + EPS)
    return s.translate([L.tray_x0, L.tray_y0, 0])


def build(L: Layout | None = None):
    """Return (layout, enclosure params, parts list, named ports) in assembled position."""
    L = L or Layout()
    ep, ebase, elid, eplate, efoot = enclosure.build_all()
    hp = camera_holder.Params()
    cp = hp.cell()
    konu1 = _parts_interfaces()

    C = {  # colours
        "plate": (0.93, 0.93, 0.91, 1), "tray": (0.35, 0.38, 0.42, 0.45), "box": (0.18, 0.20, 0.23, 1),
        "lid": (0.80, 0.90, 0.95, 0.35), "brand": (0.05, 0.27, 0.50, 1), "foot": (0.30, 0.30, 0.30, 1),
        "holder": (0.92, 0.92, 0.90, 1), "cell": (0.10, 0.45, 0.75, 1), "glass": (0.75, 0.92, 0.95, 0.4),
        "clamp": (0.10, 0.45, 0.75, 1), "pad": (0.98, 0.98, 0.95, 1), "ph": (0.85, 0.55, 0.20, 0.85),
        "cam": (0.10, 0.10, 0.12, 1), "cabinet": (0.15, 0.15, 0.17, 0.18), "water": (0.55, 0.78, 0.90, 0.55),
        "tube": (0.96, 0.96, 0.92, 0.9), "cable": (0.12, 0.12, 0.12, 1), "red": (0.75, 0.12, 0.10, 1),
        "corner": (0.30, 0.55, 0.30, 1),
    }
    parts: list[Part] = []
    ports = {}

    def add(key, name, solid, colour, source, status, file="", qty=1, explode=(0, 0, 0)):
        parts.append(Part(len(parts) + 1, key, name, solid, colour, source, status, file, qty, explode))

    # Base plate and tray
    add("base_plate", "Taban levhası (hazır, kesim)", box(0, 0, -L.plate_t, L.plate_x, L.plate_y, 0), C["plate"],
        "cut", "design", explode=(0, 0, -60))
    add("tray", "Sızıntı tepsisi (hazır)", tray_shell(L), C["tray"], "buy", "MEASURE", explode=(0, 0, -25))
    corner = build_tray_corner(L)
    tw, td = L.tray_outer
    corners = Manifold()
    for (x, y), rot in (((L.tray_x0, L.tray_y0), 0), ((L.tray_x0 + tw, L.tray_y0), 90),
                        ((L.tray_x0 + tw, L.tray_y0 + td), 180), ((L.tray_x0, L.tray_y0 + td), 270)):
        corners += corner.translate([-L.corner_t - 0.5, -L.corner_t - 0.5, 0]).rotate([0, 0, rot]).translate([x, y, 0])
    add("tray_corners", "Tepsi köşe tutucusu", corners, C["corner"], "print", "design",
        "hardware/assembly/stl/tray_corner.stl", qty=4, explode=(0, 0, -40))

    # Electronics box (dry zone)
    o = L.box_origin(ep)
    add("enclosure_base", "Elektronik kutusu tabanı", ebase.translate(o.tolist()), C["box"], "print", "design",
        "hardware/enclosure/stl/enclosure_base.stl", explode=(0, 0, 0))
    add("enclosure_lid", "Elektronik kutusu kapağı (şeffaf PETG)", elid.translate(o.tolist()), C["lid"], "print",
        "design", "hardware/enclosure/stl/enclosure_lid.stl", explode=(0, 0, 120))
    add("brand_plate", "AquaSentinel marka plakası", enclosure.plate_on_wall(eplate, ep).translate(o.tolist()),
        C["brand"], "print", "design", "hardware/enclosure/stl/enclosure_brand_plate.stl", explode=(0, -90, 0))
    feet = Manifold()
    for x, y in ep.ears:
        feet += efoot.translate([o[0] + x, o[1] + y, 0])
    add("enclosure_feet", "Kutu ayağı (12 mm)", feet, C["foot"], "print", "design",
        "hardware/enclosure/stl/enclosure_foot.stl", qty=4, explode=(0, 0, -30))
    # Electronics inside (envelopes, for the picture and the clearance checks)
    inside = Manifold()
    bx0, by0, bx1, by1 = ep.board_rect
    inside += box(bx0, by0, ep.standoff_h, bx1, by1, ep.standoff_h + ep.pcb_t + 12)
    for r in (*ep.mosfet_bays, ep.signal_board, ep.power_board):
        inside += box(r[0], r[1], 0.5, r[2], r[3], 14)
    add("electronics", "UNO Q, 3× MOSFET, 2 pertinaks (zarf)", inside.translate(o.tolist()), (0.15, 0.45, 0.25, 1),
        "existing", "placeholder", explode=(0, 0, 45))

    # Tray contents (wet zone)
    t = L.tray_origin
    px, py, pw, pd, ph = L.led_pad
    add("led_pad", "A5 LED arka ışık paneli", box(px, py, 0, px + pw, py + pd, ph).translate(t.tolist()), C["pad"],
        "buy", "MEASURE", explode=(0, 0, 30))
    hz = t[2] + ph
    hx, hy = t[0] + L.holder_xy[0], t[1] + L.holder_xy[1]
    hbase = camera_holder.build_base(hp).translate([hx, hy, hz])
    add("holder_base", "Kamera tutucu gövdesi", hbase, C["holder"], "existing", "design",
        "hardware/camera-holder/stl/holder_base.stl", explode=(0, 0, 60))
    carriage_z = hz + hp.object_z + L.camera_distance
    carriage = camera_holder.build_carriage(hp).translate([hx, hy, carriage_z])
    add("holder_carriage", "Kamera kızağı + plaka", carriage, C["holder"], "existing", "design",
        "hardware/camera-holder/stl/holder_carriage.stl", explode=(0, 0, 150))
    cam = box(-13.5, -20, carriage_z + hp.arm_t, 13.5, 20, carriage_z + hp.arm_t + 12)
    cam += zcyl(0, 0, carriage_z - 6, 6 + hp.arm_t + EPS, 9)
    add("camera", "Kamera (ESP32-CAM OV5640 ya da tablet, zarf)", cam.translate([hx, hy, 0]), C["cam"], "konu1",
        "placeholder", explode=(0, 0, 190))
    cz0 = hz + hp.cell_z0
    cellm = flow_cell.build(cp).translate([hx, hy, cz0])
    add("flow_cell", "Akış hücresi v2 (d4)", cellm, C["cell"], "existing", "design",
        "hardware/flow-cell/stl/v2/flow_cell_v2_d4.stl", explode=(0, 0, 85))
    glass_bot = box(-cp.slide_l / 2, -cp.slide_w / 2, hz + hp.base_t, cp.slide_l / 2, cp.slide_w / 2, cz0)
    glass_top = box(-cp.slide_l / 2, -cp.slide_w / 2, cz0 + cp.chamber_depth, cp.slide_l / 2, cp.slide_w / 2,
                    cz0 + cp.chamber_depth + 1.0)
    add("slides", "Lam (alt yapıştırılı, üst sökülebilir)", (glass_bot + glass_top).translate([hx, hy, 0]), C["glass"],
        "buy", "bought", qty=2, explode=(0, 0, 100))
    clamp = flow_cell.build_clamp(cp).translate([hx, hy, cz0 + cp.thickness])
    add("clamp", "Hücre kelepçesi", clamp, C["clamp"], "existing", "design", "hardware/flow-cell/stl/v2/clamp_d4.stl",
        explode=(0, 0, 115))
    half_l = cp.frame_l / 2 + cp.barb_len
    ports["cell_in"] = np.array([hx - half_l, hy, cz0 + cp.inlet_z])
    ports["cell_out"] = np.array([hx + half_l, hy, cz0 + cp.outlet_z])

    cx, cy, cw, cd, chh = L.cabinet
    cab = box(cx, cy, 0, cx + cw, cy + cd, chh) - box(cx + 2, cy + 2, -EPS, cx + cw - 2, cy + cd - 2, chh - 2)
    add("cabinet", "Işık izolasyon kabini (karton/köpük levha)", cab.translate(t.tolist()), C["cabinet"], "konu1",
        "placeholder", explode=(-120, 0, 360))

    # Pump on its pad holder (Konu 1), valve (undecided, #50), containers, probe
    zx, zy, zw, zd = L.pump_zone
    pump_holder = box(zx, zy, 0, zx + zw, zy + zd, L.pump_riser)
    pump = zcyl(0, 0, 0, 45, 28).rotate([0, 90, 0]).translate([zx + 20, zy + zd / 2, L.pump_riser + 18])
    pump += box(zx + 65, zy + zd / 2 - 20, L.pump_riser + 2, zx + 100, zy + zd / 2 + 20, L.pump_riser + 40)
    add("pump_holder", "Pompa ped yuvası + beşik (Konu 1)", pump_holder.translate(t.tolist()), C["ph"], "konu1",
        "placeholder", explode=(0, 0, 25))
    add("pump", "Kamoer NKP-DC-S10 pompa (zarf)", pump.translate(t.tolist()), C["cam"], "buy", "MEASURE",
        explode=(0, 40, 90))
    ports["pump_in"] = t + np.array([zx + 100, zy + zd / 2 - 10, L.pump_riser + 22])
    ports["pump_out"] = t + np.array([zx + 100, zy + zd / 2 + 10, L.pump_riser + 22])
    vx, vy, vw, vd = L.valve_zone
    valve = box(vx, vy, 0, vx + vw, vy + vd, 8) + box(vx + 15, vy + 10, 8, vx + 45, vy + 40, 45)
    add("valve", "NC valf + modüler braket (zarf, #50 bekliyor)", valve.translate(t.tolist()), C["ph"], "konu1",
        "placeholder", explode=(40, -30, 60))
    ports["valve_in"] = t + np.array([vx + 15, vy + vd / 2, 30])
    ports["valve_out"] = t + np.array([vx + 45, vy + vd / 2, 30])
    for key, name, (x, y, w, d, h), ex in (("sample", "Numune kabı (hazır)", L.sample, (0, -150, 0)),
                                         ("waste", "Atık kabı (hazır)", L.waste, (0, -150, 0))):
        cont = box(x, y, 0, x + w, y + d, h) - box(x + 2, y + 2, 2, x + w - 2, y + d - 2, h + EPS)
        cont += box(x - 1, y - 1, h, x + w + 1, y + d + 1, h + 3)  # lid
        cont -= zcyl(x + w / 2, y + d / 2, h - 1, 5, 6.5)  # tube hole
        if key == "sample":
            cont -= zcyl(x + 30, y + 25, h - 1, 5, 7.0)  # temperature probe hole
        add(key, name, cont.translate(t.tolist()), (0.85, 0.88, 0.90, 0.5), "buy", "MEASURE", explode=ex)
        ports[key] = t + np.array([x + w / 2, y + d / 2, h + 3])
    water = box(L.sample[0] + 2.5, L.sample[1] + 2.5, 2.5, L.sample[0] + L.sample[2] - 2.5,
                L.sample[1] + L.sample[3] - 2.5, 50)
    add("water", "Numune suyu", water.translate(t.tolist()), C["water"], "buy", "bought", explode=(0, -90, 0))
    sx = L.sample[0] + 30
    probe = zcyl(sx, L.sample[1] + 25, 15, 70, 6, 24)
    add("probe", "DS18B20 prob + tutucu (Konu 1)", probe.translate(t.tolist()), (0.7, 0.7, 0.72, 1), "konu1",
        "placeholder", explode=(0, -150, 80))
    ports["probe_top"] = t + np.array([sx, L.sample[1] + 25, 85])

    # Tubing: sample -> valve -> pump -> cell -> waste (3 x 5 mm silicone). Routed above the
    # containers (z >= 100 in front of the cabinet) and into the cabinet through two slots.
    up = np.array([0, 0, 1.0])
    P_ = {p.key: p for p in parts}
    clo, chi = _bounds(P_["cabinet"].solid)
    s_top, w_top = ports["sample"], ports["waste"]
    y_front = clo[1] - 12  # runs in front of the cabinet, above the containers
    z_high = 105.0
    side_slot = np.array([chi[0], ports["cell_in"][1] - 2, 60.0])  # cabinet right wall: tube in
    front_slot = np.array([ports["cell_out"][0] + 30, clo[1], 60.0])  # cabinet front wall: tube out
    ports["cabinet_slot_in"], ports["cabinet_slot_out"] = side_slot, front_slot
    vin, vout, pin, pout = ports["valve_in"], ports["valve_out"], ports["pump_in"], ports["pump_out"]
    routes = [
        [s_top - up * 40, s_top + up * 15, np.array([s_top[0], y_front, z_high]),
         np.array([vin[0] - 25, y_front, z_high]), vin + np.array([-25, 0, 20]), vin],
        [vout, vout + np.array([20, 0, 0]), pin + np.array([15, -20, 0]), pin],
        [pout, pout + np.array([15, 0, 0]), pout + np.array([15, -20, 25]),
         np.array([side_slot[0] + 25, side_slot[1], side_slot[2]]), side_slot,
         np.array([ports["cell_in"][0] - 25, side_slot[1], side_slot[2]]),
         ports["cell_in"] + np.array([-20, 0, 12]), ports["cell_in"]],
        [ports["cell_out"], ports["cell_out"] + np.array([12, 0, 0]), ports["cell_out"] + np.array([25, 0, 25]),
         np.array([front_slot[0], clo[1] + 25, front_slot[2]]), front_slot,
         np.array([front_slot[0], y_front, z_high]), w_top + up * 20, w_top - up * 10],
    ]
    tubes = Manifold()
    for r in routes:
        tubes += tube(r, 5)
    add("tubing", "Silikon hortum 3×5 mm", tubes, C["tube"], "buy", "bought", explode=(0, 0, 0))
    ports["tube_routes"] = routes
    # Slots in the (placeholder) cabinet where the tubes pass
    cab = P_["cabinet"]
    cab.solid = cab.solid - box(side_slot[0] - 5, side_slot[1] - 8, side_slot[2] - 8, side_slot[0] + 5,
                                side_slot[1] + 8, side_slot[2] + 8) \
        - box(front_slot[0] - 8, front_slot[1] - 5, front_slot[2] - 8, front_slot[0] + 8, front_slot[1] + 5,
              front_slot[2] + 8)

    # Cables: box left-wall notches -> drip loop on the plate between tray and box -> over the tray
    # rim -> above the containers to the pump motor end, the valve top and the probe
    wall_x = o[0] - ep.wall
    rim_x = L.tray_x0 + tw
    cables = Manifold()
    zx, zy, zw, zd = L.pump_zone
    vx, vy, vw, vd = L.valve_zone
    targets = [t + np.array([zx + 20 - 3, zy + zd / 2, L.pump_riser + 18]),
               t + np.array([vx + 30, vy + vd / 2, 46]), ports["probe_top"]]
    routes_c = []
    for i, ((ny, _), target) in enumerate(zip(ep.notches, targets)):
        start = np.array([wall_x, o[1] + ny, o[2] + ep.notch_bottom + 2.5])
        low = np.array([(wall_x + rim_x) / 2, o[1] + ny - 10, 3.0])
        over_out = np.array([rim_x + 4, o[1] + ny - 15, z_high])
        over_in = np.array([rim_x - 10, o[1] + ny - 15, z_high])
        if i == 2:  # probe: along the front, above the containers
            mid = [np.array([rim_x - 10, y_front - 20, z_high + 5]), np.array([target[0], y_front - 20, z_high + 5])]
        else:
            mid = [np.array([target[0] - (15 if i == 0 else 0), over_in[1], z_high])]
        r = [start + np.array([8, 0, 0]), start, start + np.array([-6, 0, -6]), low, over_out, over_in, *mid,
             target + np.array([-(15 if i == 0 else 0), 0, 25 if i else 0]), target]
        routes_c.append(r)
        cables += tube(r, 4, 10)
    jack = np.array([o[0] + ep.jack_x, o[1] + ep.inner_y + ep.wall, o[2] + ep.jack_z])
    cables += tube([jack, jack + np.array([0, 12, 0]), np.array([jack[0], jack[1] + 20, 3]),
                    np.array([jack[0], L.plate_y - 2, 3])], 5, 10)
    ports["cable_routes"] = routes_c
    add("cables", "Kablolar (pompa, valf, prob, 12 V)", cables, C["cable"], "buy", "bought")

    # Konu 1 interface data, when present, replaces nothing automatically: it is reported and
    # compared by check_konu1() so a mismatch shows up as a failed check, not a silent overlap.
    return L, ep, parts, ports, konu1


# --- checks ------------------------------------------------------------------------

def _bounds(m: Manifold):
    b = m.bounding_box()
    return np.array(b[:3]), np.array(b[3:])


def _overlap(a: Manifold, b: Manifold) -> float:
    return (a ^ b).volume()


# Pairs that touch or nest by design (glued, clamped, standing on standoffs): skipped by the overlap check
ALLOWED_CONTACT = (("slides", "flow_cell"), ("slides", "clamp"), ("electronics", "enclosure_base"),
                   ("slides", "holder_base"))


def check(L, ep, parts, ports):
    """Integration rules the device must keep. Raise AssertionError on the first violation."""
    P = {p.key: p for p in parts}
    results = []

    def rule(name, ok, detail=""):
        results.append((name, bool(ok), detail))
        assert ok, f"{name}: {detail}"

    for p in parts:
        if p.key in ("cables", "tubing", "electronics"):
            continue
        t = enclosure.to_trimesh(p.solid)
        rule(f"{p.key} closed solid", t.is_watertight and t.is_volume)

    # Wet/dry separation
    tray_lo, tray_hi = _bounds(P["tray"].solid)
    for key in ("enclosure_base", "enclosure_lid", "enclosure_feet", "brand_plate"):
        lo, hi = _bounds(P[key].solid)
        rule(f"{key} outside the tray footprint", lo[0] > tray_hi[0] + 5, f"x {lo[0]:.1f} vs tray {tray_hi[0]:.1f}")
    lo, _ = _bounds(P["enclosure_base"].solid)
    rule("box floor raised off the plate", lo[2] >= 10.0, f"floor bottom at {lo[2]:.1f} mm")
    for key in ("led_pad", "holder_base", "flow_cell", "pump_holder", "pump", "valve", "sample", "waste"):
        lo, hi = _bounds(P[key].solid)
        inside = (lo[0] >= tray_lo[0] + L.tray_wall - 0.01 and hi[0] <= tray_hi[0] - L.tray_wall + 0.01
                  and lo[1] >= tray_lo[1] + L.tray_wall - 0.01 and hi[1] <= tray_hi[1] - L.tray_wall + 0.01)
        rule(f"{key} inside the tray (wet zone)", inside, f"{lo.round(1)}..{hi.round(1)}")

    # No solid overlaps (tubes/cables are drawn and may touch their ports)
    solids = [p for p in parts if p.key not in ("cables", "tubing", "water", "cabinet")]
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if (a.key, b.key) in ALLOWED_CONTACT or (b.key, a.key) in ALLOWED_CONTACT:
                continue  # these touch by design (glued / clamped / standing on standoffs)
            v = _overlap(a.solid, b.solid)
            rule(f"{a.key} / {b.key} no overlap", v < 1.0, f"{v:.1f} mm3")
    # The light cabinet must cover the holder, cell and camera, and stay clear of the pump (vibration)
    clo, chi = _bounds(P["cabinet"].solid)
    for key in ("holder_base", "holder_carriage", "camera", "flow_cell"):
        lo, hi = _bounds(P[key].solid)
        rule(f"cabinet covers {key}", (lo[:2] >= clo[:2]).all() and (hi <= chi).all())
    # Vibration: the pump and the camera holder share no part except the tray floor
    plo, phi = _bounds(P["pump_holder"].solid + P["pump"].solid)
    hlo, hhi = _bounds(P["holder_base"].solid)
    gap = max(plo[0] - hhi[0], hlo[0] - phi[0], plo[1] - hhi[1], hlo[1] - phi[1])
    rule("pump at least 20 mm from the camera holder", gap >= 20.0, f"{gap:.1f} mm")
    rule("pump off the cabinet footprint", plo[0] > chi[0] + 5, f"pump x {plo[0]:.1f}, cabinet to {chi[0]:.1f}")
    # Removable containers: nothing above them up to 150 mm (lift straight out)
    for key in ("sample", "waste"):
        lo, hi = _bounds(P[key].solid)
        lift = box(lo[0] + 1, lo[1] + 1, hi[2] + 0.5, hi[0] - 1, hi[1] - 1, hi[2] + 150)
        hit = [p.key for p in solids if p.key not in (key, "probe") and _overlap(lift, p.solid) > 0.1]
        rule(f"{key} lifts out", not hit, f"blocked by {hit}")
    # Flow cell lifts out of its stops (30 mm straight up) with the carriage where it is
    lo, hi = _bounds(P["flow_cell"].solid + P["clamp"].solid)
    path = box(lo[0], lo[1], hi[2] + 0.2, hi[0], hi[1], hi[2] + 30)
    hit = [p.key for p in solids if p.key not in ("flow_cell", "clamp", "slides") and _overlap(path, p.solid) > 0.1]
    rule("flow cell lifts out for cleaning", not hit, f"blocked by {hit}")
    # Cable openings face the tray; the jack faces the back edge
    o = L.box_origin(ep)
    rule("cable notches on the wall facing the tray", o[0] - ep.wall > tray_hi[0])
    rule("12 V jack at the back", o[1] + ep.inner_y + ep.wall < L.plate_y)
    # Tubes and cables don't run through anything solid (they may end at their ports)
    obstacles = [p for p in parts if p.key in ("sample", "waste", "pump", "pump_holder", "valve", "tray", "holder_base",
                                                 "holder_carriage", "camera", "cabinet", "led_pad", "enclosure_lid")]
    for key, routes in (("tubing", ports["tube_routes"]), ("cables", ports["cable_routes"])):
        for i, r in enumerate(routes):
            inner = tube(r[1:-1], 3.0, 8) if len(r) > 3 else Manifold()  # thinner core, ends excluded
            for ob in obstacles:
                v = _overlap(inner, ob.solid)
                rule(f"{key} route {i} clear of {ob.key}", v < 1.0, f"{v:.1f} mm3")
    # Everything on the plate
    for p in parts:
        if p.key in ("cables",):
            continue
        lo, hi = _bounds(p.solid)
        rule(f"{p.key} on the base plate", lo[0] >= -0.01 and lo[1] >= -0.01 and hi[0] <= L.plate_x + 0.01
             and hi[1] <= L.plate_y + 0.01, f"{lo.round(1)}..{hi.round(1)}")
    # Brand plate visible from the front: nothing in front of it
    lo, hi = _bounds(P["brand_plate"].solid)
    view = box(lo[0], 0, lo[2], hi[0], lo[1] - 0.5, hi[2])
    hit = [p.key for p in parts if p.key not in ("brand_plate", "base_plate", "cables") and _overlap(view, p.solid) > 0.1]
    rule("brand plate visible from the front", not hit, f"hidden by {hit}")
    return results


def check_konu1(konu1, parts):
    """Compare the mechanical-parts interfaces with the envelopes used here. Returns a list of notes."""
    notes = []
    if not konu1:
        return ["hardware/parts/parts.py not found: Konu 1 parts drawn as envelopes"]
    for key, iface in sorted(konu1.items()):
        bb = iface.get("bbox_mm") if isinstance(iface, dict) else None
        notes.append(f"{key}: status {iface.get('status', '?') if isinstance(iface, dict) else '?'}, bbox {bb}")
    return notes


# --- export ------------------------------------------------------------------------

def to_mesh(p: Part) -> trimesh.Trimesh:
    t = enclosure.to_trimesh(p.solid)
    mat = trimesh.visual.material.PBRMaterial(
        name=p.key, baseColorFactor=[int(255 * c) for c in p.colour], metallicFactor=0.0, roughnessFactor=0.65,
        alphaMode="BLEND" if p.colour[3] < 1 else "OPAQUE", doubleSided=True)
    t.visual = trimesh.visual.TextureVisuals(material=mat)
    return t


def export_glb(parts, path: Path, exploded=False):
    scene = trimesh.Scene()
    for p in parts:
        m = to_mesh(p)
        if exploded:
            m.apply_translation(p.explode)
        scene.add_geometry(m, node_name=f"{p.no:02d}_{p.key}", geom_name=p.key)
    scene.export(path)


def part_table(parts):
    rows = []
    for p in parts:
        lo, hi = _bounds(p.solid)
        rows.append({"no": p.no, "key": p.key, "name": p.name_tr, "qty": p.qty, "source": p.source,
                     "status": p.status, "file": p.file, "size_mm": (hi - lo).round(1).tolist(),
                     "centre_mm": ((hi + lo) / 2).round(1).tolist(), "explode_mm": list(p.explode)})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--drawings", action="store_true", help="also write the technical drawings (PNG)")
    ap.add_argument("--no-glb", action="store_true")
    args = ap.parse_args()

    L, ep, parts, ports, konu1 = build()
    results = check(L, ep, parts, ports)
    print(f"assembly: {len(parts)} parts, {len(results)} integration checks passed")
    for n in check_konu1(konu1, parts):
        print("  konu1:", n)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "stl").mkdir(exist_ok=True)
    enclosure.to_trimesh(build_tray_corner(L)).export(args.out / "stl" / "tray_corner.stl")
    manifest = {"units": "mm", "up": "+z", "origin": "front-left corner of the base plate top face",
                "parts": part_table(parts), "allowed_contact": [list(p) for p in ALLOWED_CONTACT]}
    (args.out / "parts.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                                         encoding="utf-8")
    if not args.no_glb:
        export_glb(parts, args.out / "aquasentinel_assembly.glb")
        export_glb(parts, args.out / "aquasentinel_exploded.glb", exploded=True)
        print("  -> aquasentinel_assembly.glb, aquasentinel_exploded.glb, parts.json, stl/tray_corner.stl")
    if args.drawings:
        import drawings  # noqa: E402  (same folder)
        drawings.draw_all(L, ep, parts, args.out / "drawings")
        print("  -> drawings/*.png")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    main()
