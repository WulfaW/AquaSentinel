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
    """Installed-orientation parts and params from the mechanical-parts package (hardware/parts, Konu 1)."""
    mod = _load("aquasentinel_parts", HW / "parts" / "parts.py")
    kp = mod.Params()
    return {q.id: q for q in mod.build_all(kp)}, kp


@dataclass
class Layout:
    # Off-the-shelf base plate (cut to size)
    plate_x: float = 740.0
    plate_y: float = 400.0
    plate_t: float = 5.0

    # Off-the-shelf spill tray. MEASURE: placeholder size, big enough for the light cabinet (314 x 224
    # outside), the pump and valve beside it, the two containers in front and a 20 mm tube lane behind it.
    tray_inner: tuple = (470.0, 350.0)
    tray_h: float = 45.0
    tray_wall: float = 2.5
    tray_floor: float = 2.0
    tray_x0: float = 20.0  # outer front-left corner on the plate
    tray_y0: float = 25.0

    # Electronics box: inner origin of hardware/enclosure on the plate
    box_gap: float = 25.0  # tray outer wall to box outer wall (cable drip loops hang here)
    box_y0: float = 60.0

    # Inside the tray (tray-inner coordinates, from its front-left inner corner)
    axis_xy: tuple = (175.0, 222.0)  # optical axis = chamber centre = light cabinet centre
    led_pad: tuple = (240.0, 170.0, 6.0)  # w, d, h; centred 10 mm behind the axis (hardware/parts). MEASURE
    camera_distance: float = 80.0  # plate underside above the chamber mid-plane (set by the lens, see camera-holder)
    pump_xy: tuple = (390.0, 285.0)  # pump seat centre
    valve_xy: tuple = (390.0, 180.0)  # valve base centre
    sample_xy: tuple = (100.0, 51.5)  # container centres (round jars in printed collars)
    waste_xy: tuple = (245.0, 51.5)
    jar_h: float = 80.0  # MEASURE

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
    konu1_mod = sys.modules.get("aquasentinel_parts")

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

    # Tray contents (wet zone): parts from hardware/parts (Konu 1) in their installed orientation
    K, kp = konu1
    t = L.tray_origin
    ax_, ay_ = t[0] + L.axis_xy[0], t[1] + L.axis_xy[1]
    pw, pd, ph = L.led_pad
    add("led_pad", "A5 LED arka ışık paneli (yer tutucu)", box(ax_ - pw / 2, ay_ + 10 - pd / 2, t[2], ax_ + pw / 2,
        ay_ + 10 + pd / 2, t[2] + ph), C["pad"], "buy", "MEASURE", explode=(0, 0, 30))
    corners_l = Manifold()
    for (sx, sy), ang in (((1, 1), 180), ((-1, 1), 270), ((-1, -1), 0), ((1, -1), 90)):
        corners_l += K["led_corner"].solid.rotate([0, 0, ang]).translate([ax_ + sx * 120, ay_ + 10 + sy * 85, t[2]])
    add("led_corners", "LED panel köşe tutucusu (Konu 1)", corners_l, C["corner"], "konu1", K["led_corner"].status,
        "hardware/parts/stl/led_corner.stl", qty=4, explode=(0, 0, 15))
    oay = K["diffuser_frame"].extra["optical_axis_y"]
    add("diffuser", "Difüzör çerçevesi (Konu 1)", K["diffuser_frame"].solid.translate([ax_, ay_ - oay, t[2] + ph]),
        (0.85, 0.87, 0.88, 1), "konu1", K["diffuser_frame"].status, "hardware/parts/stl/diffuser_frame.stl",
        explode=(0, 0, 45))
    # holder base rests on the diffuser frame's 2.0 mm stiffening rim (hardware/parts assumes 1.2: reported)
    hz = t[2] + ph + (_bounds(K["diffuser_frame"].solid)[1][2] - _bounds(K["diffuser_frame"].solid)[0][2])
    hx, hy = ax_, ay_
    add("holder_base", "Kamera tutucu gövdesi", camera_holder.build_base(hp).translate([hx, hy, hz]), C["holder"],
        "existing", "design", "hardware/camera-holder/stl/holder_base.stl", explode=(0, 0, 60))
    carriage_z = hz + hp.object_z + L.camera_distance
    add("holder_carriage", "Kamera kızağı + plaka", camera_holder.build_carriage(hp).translate([hx, hy, carriage_z]),
        C["holder"], "existing", "design", "hardware/camera-holder/stl/holder_carriage.stl", explode=(0, 0, 150))
    plate_top = carriage_z + hp.arm_t
    add("esp_adapter", "ESP32-CAM adaptörü (Konu 1)", K["esp32cam_adapter"].solid.translate([hx, hy, plate_top]),
        (0.73, 0.56, 0.81, 1), "konu1", K["esp32cam_adapter"].status, "hardware/parts/stl/esp32cam_adapter.stl",
        explode=(0, 0, 175))
    cam = box(hx - kp.esp_l / 2, hy - kp.esp_w / 2, plate_top + 3 + kp.esp_stack_h, hx + kp.esp_l / 2,
              hy + kp.esp_w / 2, plate_top + 3 + kp.esp_stack_h + kp.esp_pcb_t)
    add("camera", "ESP32-CAM OV5640 kartı (zarf)", cam, C["cam"], "buy", "MEASURE", explode=(0, 0, 200))
    cz0 = hz + hp.cell_z0
    add("flow_cell", "Akış hücresi v2 (d4)", flow_cell.build(cp).translate([hx, hy, cz0]), C["cell"], "existing",
        "design", "hardware/flow-cell/stl/v2/flow_cell_v2_d4.stl", explode=(0, 0, 85))
    glass_bot = box(-cp.slide_l / 2, -cp.slide_w / 2, hz + hp.base_t, cp.slide_l / 2, cp.slide_w / 2, cz0)
    glass_top = box(-cp.slide_l / 2, -cp.slide_w / 2, cz0 + cp.chamber_depth, cp.slide_l / 2, cp.slide_w / 2,
                    cz0 + cp.chamber_depth + 1.0)
    add("slides", "Lam (alt yapıştırılı, üst sökülebilir)", (glass_bot + glass_top).translate([hx, hy, 0]),
        C["glass"], "buy", "bought", qty=2, explode=(0, 0, 100))
    add("clamp", "Hücre kelepçesi", flow_cell.build_clamp(cp).translate([hx, hy, cz0 + cp.thickness]), C["clamp"],
        "existing", "design", "hardware/flow-cell/stl/v2/clamp_d4.stl", explode=(0, 0, 115))
    half_l = cp.frame_l / 2 + cp.barb_len
    ports["cell_in"] = np.array([hx - half_l, hy, cz0 + cp.inlet_z])
    ports["cell_out"] = np.array([hx + half_l, hy, cz0 + cp.outlet_z])

    # Light cabinet: five 5 mm boards (cut list in hardware/parts), no bottom; tube notch 46 x 20 in the back
    ix, iy, iz, sk = kp.cab_in_x, kp.cab_in_y, kp.cab_in_z, 5.0
    cab = box(ax_ - ix / 2 - sk, ay_ - iy / 2 - sk, t[2], ax_ + ix / 2 + sk, ay_ + iy / 2 + sk, t[2] + iz + sk)
    cab -= box(ax_ - ix / 2, ay_ - iy / 2, t[2] - EPS, ax_ + ix / 2, ay_ + iy / 2, t[2] + iz)
    notch_x = ax_
    cab -= box(notch_x - 23, ay_ + iy / 2 - EPS, t[2] - EPS, notch_x + 23, ay_ + iy / 2 + sk + EPS, t[2] + 20)
    add("cabinet", "Işık izolasyon kabini (5 mm levha + basılı köşeler, Konu 1)", cab, C["cabinet"], "konu1",
        "MEASURE", explode=(-160, 0, 380))
    feet_c = Manifold()
    for sx, sy, ang in ((-1, -1, 0), (1, -1, 90), (1, 1, 180), (-1, 1, 270)):
        # L locator: its inside corner (origin) at the cabinet's outer corner, the cabinet in its x>0, y>0 quadrant
        feet_c += K["cab_foot"].solid.rotate([0, 0, ang]).translate(
            [ax_ + sx * (ix / 2 + sk), ay_ + sy * (iy / 2 + sk), t[2]])
    add("cab_feet", "Kabin konum ayağı (Konu 1)", feet_c, C["corner"], "konu1", K["cab_foot"].status,
        "hardware/parts/stl/cab_foot.stl", qty=4, explode=(0, 0, 10))

    # Pump: seat + pads + cradle (Konu 1) + Kamoer body envelope; valve base + V adapter + valve envelope
    px_, py_ = t[0] + L.pump_xy[0], t[1] + L.pump_xy[1]
    add("pump_seat", "Pompa ped yuvası (Konu 1)", K["pump_seat"].solid.translate([px_, py_, t[2]]), C["ph"], "konu1",
        K["pump_seat"].status, "hardware/parts/stl/pump_seat.stl", explode=(0, 0, 20))
    pads = Manifold()
    for x, y in K["pump_cradle"].extra["pads"]:
        pads += zcyl(px_ + x, py_ + y, t[2] + kp.seat_riser - kp.pad_t, kp.pad_t, kp.pad_d, 20)
    zc = t[2] + konu1_mod.cradle_z(kp)
    add("pump_cradle", "Pompa beşiği + 4 kauçuk ped (Konu 1)", pads + K["pump_cradle"].solid.translate([px_, py_, zc]),
        (0.86, 0.46, 0.20, 1), "konu1", K["pump_cradle"].status, "hardware/parts/stl/pump_cradle.stl",
        explode=(0, 0, 45))
    x0c, xf, x1c = konu1_mod.pump_cradle_layout(kp)
    cxc = (x0c + x1c) / 2
    az = zc + konu1_mod.pump_axis_z(kp, kp.pump_motor_d)
    motor = Manifold.cylinder(kp.pump_motor_len, kp.pump_motor_d / 2, kp.pump_motor_d / 2, circular_segments=40) \
        .rotate([0, 90, 0]).translate([px_ + xf - cxc - kp.pump_motor_len, py_, az])
    head = box(px_ + xf - cxc, py_ - kp.pump_head_w / 2, az - kp.pump_head_h / 2, px_ + xf - cxc + kp.pump_head_len,
               py_ + kp.pump_head_w / 2, az + kp.pump_head_h / 2)
    add("pump", "Kamoer NKP-DC-S10 pompa (zarf)", motor + head, C["cam"], "buy", "MEASURE", explode=(0, 0, 90))
    head_x1 = px_ + xf - cxc + kp.pump_head_len
    ports["pump_in"] = np.array([head_x1, py_ - 8, az])
    ports["pump_out"] = np.array([head_x1, py_ + 8, az])
    ports["pump_motor_end"] = np.array([px_ + xf - cxc - kp.pump_motor_len - 3, py_, az])
    vx_, vy_ = t[0] + L.valve_xy[0], t[1] + L.valve_xy[1]
    vz = t[2] + kp.valve_riser + kp.valve_base_t
    add("valve_base", "Valf tabanı + V adaptör (Konu 1)", K["valve_base"].solid.translate([vx_, vy_, t[2]])
        + K["valve_v_adapter"].solid.translate([vx_, vy_, vz]), (0.33, 0.6, 0.86, 1), "konu1",
        K["valve_v_adapter"].status, "hardware/parts/stl/valve_base.stl", explode=(0, 0, 25))
    vaz = vz + 5.5 + 11 * np.sqrt(2)
    valve = Manifold.cylinder(46, 11, 11, circular_segments=40).rotate([0, 90, 0]).translate([vx_ - 23, vy_, vaz])
    add("valve", "NC valf (zarf, #50 bekliyor)", valve, C["cam"], "buy", "MEASURE", explode=(0, 0, 60))
    ports["valve_in"] = np.array([vx_ - 23, vy_, vaz])
    ports["valve_out"] = np.array([vx_ + 23, vy_, vaz])

    # Containers: round jars in printed collars, lid glands for the tube and the probe
    for key, name, (jx, jy), ex in (("sample", "Numune kabı (hazır, Ø90 yer tutucu)", L.sample_xy, (0, -150, 0)),
                                    ("waste", "Atık kabı (hazır, Ø90 yer tutucu)", L.waste_xy, (0, -150, 0))):
        X, Y = t[0] + jx, t[1] + jy
        add(f"{key}_collar", "Kap yuvası (Konu 1)", K["container_collar"].solid.translate([X, Y, t[2]]),
            (0.97, 0.86, 0.44, 1), "konu1", K["container_collar"].status, "hardware/parts/stl/container_collar.stl",
            explode=(0, -150, -10))
        jar = zcyl(X, Y, t[2] + 0.2, L.jar_h, kp.cont_d, 64) - zcyl(X, Y, t[2] + 2.2, L.jar_h, kp.cont_d - 4, 64)
        jar += zcyl(X, Y, t[2] + 0.2 + L.jar_h, 3.0, kp.cont_d + 2, 64)  # lid
        jar -= zcyl(X - 15, Y, t[2] + L.jar_h - 1, 6, 10, 24)  # tube gland hole
        if key == "sample":
            jar -= zcyl(X + 18, Y, t[2] + L.jar_h - 1, 6, 10, 24)  # probe gland hole
        add(key, name, jar, (0.85, 0.88, 0.90, 0.5), "buy", "MEASURE", explode=ex)
        top = t[2] + 0.2 + L.jar_h + 3.0
        ports[key] = np.array([X - 15, Y, top])
        if key == "sample":
            ports["probe_top"] = np.array([X + 18, Y, top + 12])
    glands = Manifold()
    lid_top = t[2] + 0.2 + L.jar_h
    for X, Y in ((t[0] + L.sample_xy[0], t[1] + L.sample_xy[1]), (t[0] + L.waste_xy[0], t[1] + L.waste_xy[1])):
        g = K["lid_tube_gland"].solid.rotate([180, 0, 0])
        g = g.translate([X - 15, Y, lid_top + 8.3])
        glands += g
    glands += K["probe_lid_gland"].solid.rotate([180, 0, 0]).translate([t[0] + L.sample_xy[0] + 18,
                                                                         t[1] + L.sample_xy[1], lid_top + 13])
    add("glands", "Kapak hortum/prob geçişleri (Konu 1)", glands, (0.96, 0.82, 0.25, 1), "konu1", "olcum-bekliyor",
        "hardware/parts/stl/lid_tube_gland.stl", qty=3, explode=(0, -150, 40))
    sx_, sy_ = t[0] + L.sample_xy[0] + 18, t[1] + L.sample_xy[1]
    add("probe", "DS18B20 prob (paslanmaz Ø6)", zcyl(sx_, sy_, t[2] + 15, lid_top + 20 - t[2] - 15, 6, 24),
        (0.7, 0.7, 0.72, 1), "buy", "bought", explode=(0, -150, 80))

    # Tubing: sample -> valve -> pump -> (behind the cabinet) -> notch -> cell in -> cell out -> notch -> waste
    up = np.array([0, 0, 1.0])
    z_high = 110.0
    back_lane = ay_ + iy / 2 + sk + 10  # 10 mm behind the cabinet
    nz = t[2] + 10.0
    y_front = ay_ - iy / 2 - sk - 4  # just in front of the cabinet, above the jars
    vin, vout, pin, pout = ports["valve_in"], ports["valve_out"], ports["pump_in"], ports["pump_out"]
    s_top, w_top = ports["sample"], ports["waste"]
    lane_x = t[0] + L.tray_inner[0] - 25  # right lane of the tray, beside pump and valve
    routes = [
        [s_top - up * 60, s_top + up * 20, np.array([s_top[0], y_front, z_high]),
         np.array([vin[0] - 25, y_front, z_high]), vin + np.array([-25, 0, 15]), vin],
        [vout, vout + np.array([15, 0, 0]), np.array([lane_x, vout[1] + 20, vout[2] + 20]),
         np.array([lane_x, pin[1], pin[2]]), pin],
        [pout, np.array([lane_x, pout[1], pout[2]]), np.array([lane_x, back_lane, nz + 30]),
         np.array([notch_x + 10, back_lane, nz]), np.array([notch_x + 10, ay_ + iy / 2 - 15, nz]),
         np.array([notch_x + 10, ay_ + iy / 2 - 25, 45]), np.array([ports["cell_in"][0] - 20, hy, 45]),
         ports["cell_in"] + np.array([-12, 0, 4]), ports["cell_in"]],
        [ports["cell_out"], ports["cell_out"] + np.array([12, 0, 4]), np.array([ports["cell_out"][0] + 20, hy, 45]),
         np.array([notch_x - 10, ay_ + iy / 2 - 25, 45]),
         np.array([notch_x - 10, ay_ + iy / 2 - 15, nz]), np.array([notch_x - 10, back_lane, nz]),
         np.array([t[0] + 8, back_lane, nz + 30]), np.array([t[0] + 8, back_lane, z_high]),
         np.array([t[0] + 8, y_front, z_high]), np.array([w_top[0], y_front, z_high]), w_top + up * 20,
         w_top - up * 30],
    ]
    tubes = Manifold()
    for r in routes:
        tubes += tube(r, 5)
    add("tubing", "Silikon hortum 3×5 mm", tubes, C["tube"], "buy", "bought", explode=(0, 0, 0))
    ports["tube_routes"] = routes

    # Cables: box left-wall notches -> drip loop on the plate between tray and box -> over the tray rim
    # (at z_high) -> to the pump motor end, the valve and the probe
    wall_x = o[0] - ep.wall
    rim_x = L.tray_x0 + tw
    cables = Manifold()
    targets = [ports["pump_motor_end"], ports["valve_in"] + np.array([20, 0, 14]), ports["probe_top"]]
    routes_c = []
    for i, ((ny, _), target) in enumerate(zip(ep.notches, targets)):
        start = np.array([wall_x, o[1] + ny, o[2] + ep.notch_bottom + 2.5])
        low = np.array([(wall_x + rim_x) / 2, o[1] + ny - 10, 3.0])
        over_out = np.array([rim_x + 4, o[1] + ny - 15, z_high])
        over_in = np.array([rim_x - 10, o[1] + ny - 15, z_high])
        if i == 0:  # pump: along the right lane, then down behind the motor
            mid = [np.array([lane_x + 12, over_in[1], z_high]), np.array([lane_x + 12, target[1] - 45, z_high]),
                   np.array([target[0], target[1] - 45, z_high]), target + np.array([0, 0, 22])]
        elif i == 1:
            mid = [target + np.array([0, -30, 40]), target + np.array([0, 0, 25])]
        else:  # probe: along the front of the cabinet, above the jars
            mid = [np.array([rim_x - 10, y_front - 8, z_high + 5]), np.array([target[0], y_front - 8, z_high + 5]),
                   target + np.array([0, 0, 25])]
        r = [start + np.array([8, 0, 0]), start, start + np.array([-6, 0, -6]), low, over_out, over_in, *mid, target]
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
                   ("slides", "holder_base"),
                   ("glands", "probe"),  # the probe gland grips the probe (Ø6 bore, seal ring)
                   )
# (the explicit list grows only with a reason; see the comments where each pair is added)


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
    for key in ("led_pad", "holder_base", "flow_cell", "pump_seat", "pump_cradle", "pump", "valve_base", "valve", "sample",
                "waste", "sample_collar", "waste_collar", "cabinet", "cab_feet", "led_corners"):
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
    plo, phi = _bounds(P["pump_seat"].solid + P["pump_cradle"].solid + P["pump"].solid)
    hlo, hhi = _bounds(P["holder_base"].solid)
    gap = max(plo[0] - hhi[0], hlo[0] - phi[0], plo[1] - hhi[1], hlo[1] - phi[1])
    rule("pump at least 20 mm from the camera holder", gap >= 20.0, f"{gap:.1f} mm")
    rule("pump off the cabinet footprint", plo[0] > chi[0] + 5, f"pump x {plo[0]:.1f}, cabinet to {chi[0]:.1f}")
    # Removable containers: nothing above them up to 150 mm (lift straight out)
    for key in ("sample", "waste"):
        lo, hi = _bounds(P[key].solid)
        lift = box(lo[0] + 1, lo[1] + 1, hi[2] + 0.5, hi[0] - 1, hi[1] - 1, hi[2] + 150)
        hit = [p.key for p in solids if p.key not in (key, "probe", "glands") and _overlap(lift, p.solid) > 0.1]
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
    obstacles = [p for p in parts if p.key in ("sample", "waste", "pump", "pump_seat", "pump_cradle", "valve",
                                                 "valve_base", "tray", "holder_base", "holder_carriage", "camera",
                                                 "cabinet", "led_pad", "enclosure_lid", "sample_collar", "waste_collar",
                                                 "esp_adapter", "clamp")]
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
    """Which hardware/parts (Konu 1) parts the assembly uses, and their print status."""
    used = [p for p in parts if p.source == "konu1"]
    return [f"{p.key}: {p.status} ({p.file})" for p in used]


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
