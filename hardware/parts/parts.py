"""Parametric AquaSentinel mechanical parts -> STL (design only: nothing here has been printed yet).

The parts that were still missing around the flow cell v2 and the camera holder:

  pump        Kamoer NKP-DC-S10 cradle (V-blocks + cable ties, works for a range of motor sizes)
              and a pad seat (tub on a riser) so the pump floats on rubber pads
  valve       modular valve base (M3 grid, nuts from below) + two swappable adapters (V-block, flat strap)
  tube        clips for 3 x 5 mm silicone tube: single, triple, tray-edge
  containers  sample / waste container collar, lid tube gland (with vent), DS18B20 probe gland and rim clip
  camera      ESP32-CAM adapter for the camera holder's plate, tablet shelf legs and stops
  light       LED panel corners, diffuser frame, light cabinet corners/clips/feet/grommet
  scale       calibration target that drops into the holder's cell stops at the chamber's
              *apparent* mid-depth (refraction through glass and water included)
  flow cell   alternative v2 cell with vertical sockets for ready-made M5 hose fittings instead of the
              printed barbs (the v2 cell itself is not changed: it is imported from ../flow-cell)

Many real dimensions are not known yet (pump, valve, camera board, tablet, containers, pads, tray).
They are parameters with **placeholder** defaults; every part lists the measurements it needs
(MEASUREMENTS below) and is marked "olcum-bekliyor" until they are taken. Nothing is marked
production-ready.

    pip install manifold3d trimesh numpy matplotlib
    python hardware/parts/parts.py --preview          # build, check, export STL + interfaces.json + pictures
    python hardware/parts/parts.py --out /tmp/parts   # CI: build and check only into a temp folder

Importing this module builds nothing: use INTERFACES / MEASUREMENTS / build_all(Params()).

Coordinates (installed orientation): origin at the centre of the part's footprint, z = 0 on the face it
sits on, +x along the water flow / to the device's right, +y towards the back. STL files are in print
orientation. All dimensions in mm.
"""

import argparse
import importlib.util
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

HERE = Path(__file__).resolve().parent
EPS = 0.01
SEG = 48
PLA_DENSITY = 1.24  # g/cm3
PETG_DENSITY = 1.27


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


flow_cell = _load("flow_cell", HERE.parent / "flow-cell" / "flow_cell.py")
camera_holder = _load("camera_holder", HERE.parent / "camera-holder" / "camera_holder.py")


# --------------------------------------------------------------------------------------------------
# Physical measurements the design depends on. "default" is the value the STL was built with.
# kind: "placeholder" = guessed, must be measured before printing the part for real;
#       "nominal"     = from the BOM / seller page, confirm with calipers;
#       "standard"    = published standard or datasheet value, confirm on the real part.
# --------------------------------------------------------------------------------------------------
MEASUREMENTS = {
    "M01": dict(what="Pompa motor gövdesinin çapı (silindir kısmı)", tool="kumpas", default=28.0,
                kind="placeholder", param="pump_motor_d", used_by=["pump_cradle"]),
    "M02": dict(what="Pompa motor gövdesinin boyu (kafanın arka yüzünden motor arka kapağına)", tool="kumpas",
                default=45.0, kind="placeholder", param="pump_motor_len", used_by=["pump_cradle"]),
    "M03": dict(what="Pompa kafasının genişliği × yüksekliği × derinliği ve kafanın motor eksenine göre alt kenarı",
                tool="kumpas", default="42 × 42 × 30", kind="placeholder",
                param="pump_head_w/h/len", used_by=["pump_cradle", "pump_seat"]),
    "M04": dict(what="Pompa hortum giriş/çıkış uçlarının yeri (kafanın hangi yüzünden çıkıyor)", tool="göz + kumpas",
                default="kafanın yanlarından", kind="placeholder", param="-", used_by=["pump_seat"]),
    "M05": dict(what="Titreşim pedi: çap ve kalınlık (alınacak/kesilecek kauçuk ayak veya EVA)", tool="kumpas",
                default="Ø10 × 3", kind="placeholder", param="pad_d/pad_t",
                used_by=["pump_cradle", "pump_seat", "valve_base"]),
    "M06": dict(what="Valf gövdesi: genişlik/çap, boy, port ekseni yüksekliği, kendi montaj delikleri var mı",
                tool="kumpas", default="Ø10–30 aralığı", kind="placeholder", param="valve_*",
                used_by=["valve_v_adapter", "valve_strap_adapter"]),
    "M07": dict(what="Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap)", tool="kumpas", default=5.0,
                kind="nominal", param="tube_od", used_by=["tube_clip_1", "tube_clip_3", "tube_clip_edge",
                                                          "lid_tube_gland", "cab_grommet"]),
    "M08": dict(what="Damlama tepsisinin kenar (duvar) kalınlığı, klipsin takılacağı yerde", tool="kumpas",
                default=2.0, kind="placeholder", param="tray_rim_t", used_by=["tube_clip_edge"]),
    "M09": dict(what="Numune ve atık kabı: dış çap (yuvarlak) ya da dış en × boy (köşeli), dip kısmında",
                tool="kumpas / cetvel", default="Ø90", kind="placeholder", param="cont_d",
                used_by=["container_collar"]),
    "M10": dict(what="Kap kapağının et kalınlığı (delinecek yerde)", tool="kumpas", default=1.5,
                kind="placeholder", param="lid_t", used_by=["lid_tube_gland", "probe_lid_gland"]),
    "M11": dict(what="Kap ağzı kenarının et kalınlığı (kapaksız kullanımda prob klipsi için)", tool="kumpas",
                default=2.0, kind="placeholder", param="cont_rim_t", used_by=["probe_rim_clip"]),
    "M12": dict(what="DS18B20 prob kılıfı çapı (satıcı 6 × 30 mm diyor)", tool="kumpas", default=6.0,
                kind="nominal", param="probe_d", used_by=["probe_lid_gland", "probe_rim_clip"]),
    "M13": dict(what="ESP32-CAM kartı en × boy × PCB kalınlığı (Ai-Thinker: 27 × 40,5 mm)", tool="kumpas",
                default="27 × 40,5 × 1,0", kind="standard", param="esp_w/esp_l/esp_pcb_t",
                used_by=["esp32cam_adapter"]),
    "M14": dict(what="ESP32-CAM: PCB ön yüzünden lens ön yüzüne yükseklik ve en alçak bileşen; lens merkezinin "
                     "kartın kısa kenarına ve uzun kenarına uzaklığı", tool="kumpas",
                default="8,5 / lens kart ortasında", kind="placeholder", param="esp_stack_h/esp_lens_dx/esp_lens_dy",
                used_by=["esp32cam_adapter"]),
    "M15": dict(what="ESP32-CAM: PCB kenarından ilk lehim noktasına / bileşene mesafe (raylar kenardan ne kadar tutabilir)",
                tool="kumpas / büyüteç", default=0.8, kind="placeholder", param="esp_grip",
                used_by=["esp32cam_adapter"]),
    "M16": dict(what="Tablet: en × boy × kalınlık, arka kamera lensinin iki kenara uzaklığı, kamera çıkıntısı",
                tool="cetvel + kumpas", default="-", kind="placeholder", param="tablet_*",
                used_by=["tablet_stop", "tablet_shelf (levha)"]),
    "M17": dict(what="Tablet kamerasının net odaklayabildiği en yakın mesafe (cetvelle deneyerek)", tool="cetvel",
                default="80–120", kind="placeholder", param="-", used_by=["tablet_leg_* yüksekliği"]),
    "M18": dict(what="Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha)", tool="kumpas",
                default=5.0, kind="placeholder", param="board_t",
                used_by=["tablet_shelf_corner", "cab_corner_top", "cab_edge_clip", "cab_grommet"]),
    "M19": dict(what="LED kopya (tracing) paneli: dış en × boy × kalınlık, USB kablosunun çıktığı kenar", tool="cetvel",
                default="-", kind="placeholder", param="-", used_by=["led_corner yerleşimi", "ışık kabini iç ölçüsü"]),
    "M20": dict(what="Hazır M5 hortum bağlantısı (plastik, 3 mm hortum ucu): diş boyu, altıgen anahtar ağzı, "
                     "toplam boy; ya da yapıştırılacak düz bağlantının gövde çapı",
                tool="kumpas", default="M5 × 5 mm diş", kind="placeholder", param="fit_*",
                used_by=["flow_cell_alt_d4", "flow_cell_alt_d5"]),
    "M21": dict(what="Lam (cam) kalınlığı: alt ve üst lam", tool="kumpas", default=1.1, kind="nominal",
                param="glass_t", used_by=["scale_target_d4", "scale_target_d5"]),
}


@dataclass
class Params:
    # --- common hardware (standard parts) ---
    m3_clear: float = 3.4
    m3_head_cb: float = 6.8  # counterbore for an M3 cheese/pan head
    nut_af: float = 5.9  # M3 nut 5.5 AF + print clearance (the flow cell uses 5.7 + 0.2)
    nut_t: float = 2.6
    tie_w: float = 4.6  # slot for 3.6 mm cable ties
    tie_h: float = 2.2

    # --- rubber pads (M05) ---
    pad_d: float = 10.0
    pad_t: float = 3.0
    pad_pocket: float = 1.2  # pocket depth that locates a pad

    # --- pump (M01-M04, all placeholders) ---
    pump_motor_d: float = 28.0
    pump_motor_len: float = 45.0
    pump_head_w: float = 42.0
    pump_head_h: float = 42.0
    pump_head_len: float = 30.0
    cradle_w: float = 52.0
    cradle_t: float = 4.0
    vblock_t: float = 7.0  # along the motor axis
    vblock_span: float = 30.0  # outside rear block to outside front block: motor must be at least this long
    v_apex_z: float = 12.0  # height of the V's apex above the cradle's underside: lifts the motor so the head clears
    v_depth: float = 16.0  # V from apex to top: holds motors of Ø 18-40 mm
    seat_riser: float = 25.0  # pads sit this high above the tray floor (Konu 2: pump in the tray, on a riser)
    seat_gap: float = 2.5  # free gap between the cradle and the seat's corner posts (nothing rigid touches)
    seat_post_h: float = 10.0  # posts rise this far above the cradle's underside

    # --- valve (M06) ---
    valve_grid: float = 10.0
    valve_base_x: float = 64.0
    valve_base_y: float = 44.0
    valve_base_t: float = 5.0
    valve_riser: float = 20.0
    valve_v_depth: float = 13.0  # bodies Ø 10-32 mm

    # --- tube (M07, M08) ---
    tube_od: float = 5.0
    clip_len: float = 8.0  # along the tube
    clip_wall: float = 1.8
    clip_open: float = 0.72  # opening / tube OD: snaps over, then holds
    tray_rim_t: float = 2.0

    # --- containers (M09-M12) ---
    cont_d: float = 90.0
    collar_h: float = 14.0
    collar_wall: float = 2.4
    collar_clear: float = 1.5  # diameter clearance
    lid_t: float = 1.5
    lid_hole: float = 10.0  # drill this in the lid
    probe_d: float = 6.0
    cont_rim_t: float = 2.0

    # --- ESP32-CAM (M13-M15) ---
    esp_w: float = 27.0
    esp_l: float = 40.5
    esp_pcb_t: float = 1.0
    esp_stack_h: float = 8.5  # PCB front face to the plate (lens + module height)
    esp_grip: float = 0.8
    esp_lens_dx: float = 0.0  # lens centre from the board centre, along the board (placeholder)

    # --- tablet shelf + light cabinet board (M16-M18) ---
    board_t: float = 5.0
    leg_col: float = 18.0
    peg: float = 8.0
    peg_h: float = 6.0
    peg_clear: float = 0.3

    # --- light cabinet (M19) ---
    cab_in_x: float = 300.0  # inside width (along the cell)
    cab_in_y: float = 210.0  # inside depth
    cab_in_z: float = 215.0  # inside height (holder column 192 + pad + margin)
    cab_skin: float = 2.0
    cab_leg: float = 18.0  # how far a corner angle covers each board

    # --- scale target / flow cell alt (M20, M21) ---
    glass_t: float = 1.1
    n_glass: float = 1.52
    n_water: float = 1.333
    fit_tap_d: float = 4.2  # M5 tap drill; a nylon M5 fitting can also self-thread into PLA/PETG
    fit_depth: float = 6.0
    boss_l: float = 14.0
    boss_w: float = 12.0
    boss_h: float = 12.0

    def holder(self, depth=4.0):
        return camera_holder.Params(cell_depth=depth)


# --------------------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------------------
def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    return Manifold.cube([sx, sy, sz]).translate([x - sx / 2, y - sy / 2, z])


def zcyl(d, h, x=0.0, y=0.0, z=0.0, seg=SEG):
    return Manifold.cylinder(h, d / 2, d / 2, circular_segments=seg).translate([x, y, z])


def ycyl(d, length, x, y0, z, seg=32):
    return Manifold.cylinder(length, d / 2, d / 2, circular_segments=seg).rotate([-90, 0, 0]).translate([x, y0, z])


def xcyl(d, length, x0, y, z, seg=32):
    return Manifold.cylinder(length, d / 2, d / 2, circular_segments=seg).rotate([0, 90, 0]).translate([x0, y, z])


def rbox(sx, sy, sz, r=3.0, x=0.0, y=0.0, z=0.0):
    """Box with rounded vertical edges."""
    r = min(r, sx / 2 - EPS, sy / 2 - EPS)
    cs = CrossSection.square([sx - 2 * r, sy - 2 * r], center=True).offset(r, join_type=_round(), circular_segments=24)
    return Manifold.extrude(cs, sz).translate([x, y, z])


def _round():
    from manifold3d import JoinType
    return JoinType.Round


def hex_nut(af, h, x, y, z):
    return Manifold.cylinder(h, af / math.sqrt(3), af / math.sqrt(3), circular_segments=6).translate([x, y, z])


def m3_cb(p, x, y, t, cb_depth=None):
    """Vertical M3 clearance hole through a plate of thickness t (bottom at z=0) with a head counterbore on top."""
    h = zcyl(p.m3_clear, t + 2 * EPS, x, y, -EPS, seg=24)
    if cb_depth:
        h += zcyl(p.m3_head_cb, cb_depth + EPS, x, y, t - cb_depth, seg=32)
    return h


def profile_x(points_cs: CrossSection, length):
    """Extrude a (y, z) profile along +x, centred on x = 0 (installed orientation)."""
    # CrossSection (u, v) = (y, z). rotate(90): (u, v) -> (-v, u); extrude along Z; rotate y+90: (X, Y, Z) -> (Z, Y, -X)
    m = Manifold.extrude(points_cs.rotate(90), length).rotate([0, 90, 0])
    return m.translate([-length / 2, 0, 0])


def poly(pts):
    return CrossSection([pts])


def rect2(u0, v0, u1, v1):
    return poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def circle2(d, u, v, seg=SEG):
    return CrossSection.circle(d / 2, seg).translate([u, v])


def is_solid_at(m: Manifold, pt) -> bool:
    return (m ^ Manifold.cube([0.05, 0.05, 0.05], center=True).translate(list(pt))).volume() > 0


def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def bbox(m: Manifold):
    b = m.bounding_box()
    return np.asarray(b[:3]), np.asarray(b[3:])


# --------------------------------------------------------------------------------------------------
# Part record
# --------------------------------------------------------------------------------------------------
@dataclass
class Part:
    id: str
    group: str
    title: str  # Turkish, for the team
    solid: Manifold  # installed orientation
    qty: int = 1
    material: str = "PLA"
    print_rot: tuple = (0, 0, 0)  # rotation (deg, xyz) from installed to print orientation
    status: str = "olcum-bekliyor"  # or "numune-basilabilir": the geometry does not depend on an open measurement
    needs: list = field(default_factory=list)
    seat: str = ""
    holes: list = field(default_factory=list)  # [{x, y, d, screw, note}] in installed coordinates
    hardware: str = ""
    print_notes: str = ""
    accept: str = ""
    extra: dict = field(default_factory=dict)

    def print_solid(self) -> Manifold:
        m = self.solid.rotate(list(self.print_rot))
        lo, hi = bbox(m)
        return m.translate([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])


# --------------------------------------------------------------------------------------------------
# pump
# --------------------------------------------------------------------------------------------------
def pump_cradle_layout(p: Params):
    """x positions (installed): rear V-block, front V-block (its front face is the head's stop), plate ends."""
    x_rear0 = 0.0
    x_front1 = p.vblock_span
    plate_x1 = x_front1 + p.pump_head_len  # the plate continues under the head so the pads straddle the CoG
    return x_rear0, x_front1, plate_x1


def cradle_z(p: Params):
    """Height of the cradle's underside above the tray floor: the pad's top is at seat_riser, and the pad
    sinks pad_pocket into the cradle's pocket."""
    return p.seat_riser - p.pad_pocket


def pump_axis_z(p: Params, d):
    return p.v_apex_z + d / math.sqrt(2)  # 90 degree V


def build_pump_cradle(p: Params):
    x0, xf, x1 = pump_cradle_layout(p)
    L = x1 - x0
    cx = (x0 + x1) / 2
    w = p.cradle_w
    plate = rbox(L, w, p.cradle_t, r=4, x=cx)
    v_top_half = p.v_depth  # 90 degree V: half-width = depth
    block_h = p.v_apex_z + p.v_depth
    vb = []
    for xb in (x0 + p.vblock_t / 2, xf - p.vblock_t / 2):
        b = box(p.vblock_t, w, block_h, x=xb)
        notch = poly([(-v_top_half - 0.01, block_h + 0.01), (0, p.v_apex_z), (v_top_half + 0.01, block_h + 0.01)])
        b -= profile_x(notch, p.vblock_t + 2 * EPS).translate([xb, 0, 0])
        # cable-tie tunnel under the V, along y, plus the tie's exit up the block side
        b -= box(p.tie_w, w + 2, p.tie_h, x=xb, z=p.v_apex_z - 3.0 - p.tie_h)
        vb.append(b)
    m = plate + vb[0] + vb[1]
    # lightening/inspection window in the plate between the blocks (also lets a tie pass)
    m -= rbox(xf - x0 - 2 * p.vblock_t - 6, w - 20, p.cradle_t + 2 * EPS, r=3, x=(x0 + xf) / 2, z=-EPS)
    # pad pockets on the underside
    for x, y in pump_pad_xy(p):
        m -= zcyl(p.pad_d + 0.6, p.pad_pocket + EPS, x, y, -EPS)
    m = m.translate([-cx, 0, 0])
    return m


def pump_pad_xy(p: Params):
    x0, xf, x1 = pump_cradle_layout(p)
    inset = p.pad_d / 2 + 3.0
    return [(x, sy * (p.cradle_w / 2 - inset)) for x in (x0 + inset, x1 - inset) for sy in (-1, 1)]


def build_pump_seat(p: Params):
    """Tub on a riser: four pillars carry the pads, four corner posts stop the cradle walking, nothing rigid touches it."""
    x0, xf, x1 = pump_cradle_layout(p)
    cx = (x0 + x1) / 2
    L, W = x1 - x0, p.cradle_w
    floor_t = 2.4
    g = p.seat_gap
    post = 6.0
    ox, oy = L + 2 * (g + post), W + 2 * (g + post)
    top = p.seat_riser + p.seat_post_h  # posts reach above the cradle's underside
    m = rbox(ox, oy, floor_t, r=4)
    pillar_h = p.seat_riser - p.pad_t + p.pad_pocket  # pad sits in a pocket on top of the pillar
    for x, y in pump_pad_xy(p):
        x -= cx
        pil = zcyl(p.pad_d + 6, pillar_h, x, y, 0)
        pil -= zcyl(p.pad_d + 0.6, p.pad_pocket + EPS, x, y, pillar_h - p.pad_pocket)
        m += pil
    for sx in (-1, 1):
        for sy in (-1, 1):
            # L-shaped corner post
            px, py = sx * (L / 2 + g + post / 2), sy * (W / 2 + g + post / 2)
            m += box(post, 18, top, x=px, y=py - sy * (18 - post) / 2)
            m += box(18, post, top, x=px - sx * (18 - post) / 2, y=py)
    # side stiffening walls (low, so the tubes can leave over them), with drain gaps at the floor
    for sy in (-1, 1):
        wall = box(ox - 2 * post, 2.4, p.seat_riser * 0.6, y=sy * (oy / 2 - 1.2))
        wall -= box(10, 3, 3, y=sy * (oy / 2 - 1.2), z=-EPS)
        m += wall
    # drain holes in the floor, anti-slip pad pockets underneath, optional M3 holes for a base board
    for sx in (-1, 1):
        for sy in (-1, 1):
            m -= zcyl(p.pad_d + 0.6, p.pad_pocket + EPS, sx * (L / 2 - 4), sy * (W / 2 - 14), -EPS)
    m -= zcyl(6, floor_t + 2 * EPS, 0, 0, -EPS)
    holes = [(sx * (ox / 2 - post - 6), 0.0) for sx in (-1, 1)]
    for x, y in holes:
        m -= m3_cb(p, x, y, floor_t)
    return m, holes, (ox, oy)


# --------------------------------------------------------------------------------------------------
# valve
# --------------------------------------------------------------------------------------------------
def valve_grid_xy(p: Params):
    nx = int((p.valve_base_x / 2 - 7) // p.valve_grid)
    ny = int((p.valve_base_y / 2 - 6) // p.valve_grid)
    return [(i * p.valve_grid, j * p.valve_grid) for i in range(-nx, nx + 1) for j in range(-ny, ny + 1)]


def build_valve_base(p: Params):
    """Plate on four legs with an M3 grid; hex nuts are pushed into traps from below before it is set down."""
    t = p.valve_base_t
    z0 = p.valve_riser
    m = rbox(p.valve_base_x, p.valve_base_y, t, r=4, z=z0)
    leg = 10.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (p.valve_base_x / 2 - leg / 2), sy * (p.valve_base_y / 2 - leg / 2)
            l = box(leg, leg, z0 + EPS, x=x, y=y)
            l -= zcyl(p.pad_d + 0.6, p.pad_pocket + EPS, x, y, -EPS) if p.pad_d + 0.6 < leg else zcyl(0.1, 0.1, x, y, -1)
            m += l
    for x, y in valve_grid_xy(p):
        m -= zcyl(p.m3_clear, t + 2 * EPS, x, y, z0 - EPS, seg=24)
        m -= hex_nut(p.nut_af, p.nut_t + EPS, x, y, z0 - EPS)
    # lengthwise ribs under the plate between the legs (stiffness; printed upside down they are walls)
    for sy in (-1, 1):
        m += box(p.valve_base_x - 2 * leg + 2 * EPS, 2.4, 6.0 + EPS, y=sy * (p.valve_base_y / 2 - 1.2), z=z0 - 6.0)
    return m


def build_valve_v_adapter(p: Params):
    """V-block on a slotted plate: takes round valve bodies Ø 10-32 mm, held by two cable ties."""
    px, py, t = 40.0, 40.0, 3.0
    m = rbox(px, py, t, r=3)
    apex = t + 2.5
    h = apex + p.valve_v_depth
    for xb in (-px / 2 + 4, px / 2 - 4):
        b = box(8, py, h, x=xb)
        notch = poly([(-p.valve_v_depth - 0.01, h + 0.01), (0, apex), (p.valve_v_depth + 0.01, h + 0.01)])
        b -= profile_x(notch, 8 + 2 * EPS).translate([xb, 0, 0])
        b -= box(p.tie_w, py + 2, p.tie_h, x=xb, z=apex - 2.0 - p.tie_h + 1.0)
        m += b
    slots = _slots_on_grid(p)
    for s in slots:
        m -= s
    return m, slots


def _slots_on_grid(p: Params):
    """Two M3 slots at y = +-valve_grid, sliding +-5 mm along x: any 10 mm grid position is reachable."""
    out = []
    for sy in (-1, 1):
        s = Manifold.hull(zcyl(p.m3_clear, 10, -5, sy * p.valve_grid, -1, seg=24) + zcyl(p.m3_clear, 10, 5, sy * p.valve_grid, -1, seg=24))
        out.append(s)
    return out


def build_valve_strap_adapter(p: Params):
    """Flat plate with two pairs of cable-tie slots, for a box-shaped valve body."""
    px, py, t = 40.0, 40.0, 3.0
    m = rbox(px, py, t, r=3)
    for s in _slots_on_grid(p):
        m -= s
    for xb in (-14.0, 14.0):
        for sy in (-1, 1):
            m -= box(p.tie_w, p.tie_h + 0.4, t + 2 * EPS, x=xb, y=sy * 15.0, z=-EPS)
    # low side rails keep a box body square on the plate
    for sx in (-1, 1):
        m += box(2.0, 28.0, t + 3.0, x=sx * (px / 2 - 1.0), z=0)
    return m


# --------------------------------------------------------------------------------------------------
# tube clips (profiles in the y-z plane, extruded along the tube = x)
# --------------------------------------------------------------------------------------------------
def _c_ring(p: Params, u, v):
    """C-shaped ring opening towards +v, tube centre at (u, v)."""
    ri = (p.tube_od + 0.2) / 2
    ro = ri + p.clip_wall
    ring = circle2(2 * ro, u, v) - circle2(2 * ri, u, v)
    gap = p.clip_open * p.tube_od
    ring -= rect2(u - gap / 2, v, u + gap / 2, v + ro + 1)
    ring = ring.offset(-0.3, _round(), circular_segments=16).offset(0.3, _round(), circular_segments=16)  # blunt tips >= 0.6
    return ring, ro


def build_tube_clip(p: Params, n: int):
    tab_t = 3.0
    ri = (p.tube_od + 0.2) / 2
    ro = ri + p.clip_wall
    pitch = 2 * ro + 1.5
    us = [(i - (n - 1) / 2) * pitch for i in range(n)]
    half = (us[-1] + ro) + 8.0
    prof = rect2(-half, 0, half, tab_t)
    for u in us:
        ring, _ = _c_ring(p, u, tab_t + ro - 0.6)
        prof += ring
    m = profile_x(prof, p.clip_len)
    holes = [(0.0, s * (half - 4.5)) for s in (-1, 1)]
    for x, y in holes:
        m -= zcyl(p.m3_clear, tab_t + 2 * EPS, x, y, -EPS, seg=24)
    return m, holes


def build_tube_clip_edge(p: Params):
    """Slides down onto the tray's rim; the tube rides on the outside face."""
    gap = p.tray_rim_t - 0.15  # light interference
    leg, top, wall = 12.0, 2.5, 2.2
    # inverted U: rim occupies u in [0, gap], from v = -leg up to 0
    prof = rect2(-wall, -leg, gap + wall, top) - rect2(0, -leg - 1, gap, 0)
    # lead-in chamfers at the legs' tips
    prof -= poly([(-0.01, -leg - 0.01), (0.8, -leg - 0.01), (-0.01, -leg + 1.5)])
    prof -= poly([(gap + 0.01, -leg - 0.01), (gap - 0.8, -leg - 0.01), (gap + 0.01, -leg + 1.5)])
    ring, ro = _c_ring(p, 0, 0)
    ring = ring.rotate(90)  # opening towards -u, away from the rim; the ring sits on the outside leg
    prof += ring.translate([-wall - ro + 0.6, -leg / 2])
    m = profile_x(prof, p.clip_len)
    # installed origin: centre of footprint, z = 0 at the lowest point
    lo, hi = bbox(m)
    return m.translate([0, -(lo[1] + hi[1]) / 2, -lo[2]])


# --------------------------------------------------------------------------------------------------
# containers and probe
# --------------------------------------------------------------------------------------------------
def build_container_collar(p: Params):
    """Ring that locates a round container on the tray/board; it lifts straight out."""
    di = p.cont_d + p.collar_clear
    do = di + 2 * p.collar_wall
    m = zcyl(do, p.collar_h, seg=96) - zcyl(di, p.collar_h + 2 * EPS, z=-EPS, seg=96)
    holes = []
    for k in range(3):
        a = math.radians(90 + 120 * k)
        r = do / 2 + 5.0
        x, y = r * math.cos(a), r * math.sin(a)
        ear = Manifold.hull(zcyl(11, 3, x, y) + zcyl(11, 3, (do / 2 - 2) * math.cos(a), (do / 2 - 2) * math.sin(a)))
        ear -= zcyl(di, 4, z=-EPS, seg=96)
        m += ear
        m -= m3_cb(p, x, y, 3.0)
        holes.append((round(x, 2), round(y, 2)))
    # drain notches so spilled water doesn't pool inside the ring
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m -= box(8, do, 2.0, z=-EPS).rotate([0, 0, math.degrees(a)]) ^ (zcyl(do + 2, 3, z=-1) - zcyl(di - 2, 3, z=-1))
    return m, holes


def build_lid_gland(p: Params, bore: float, probe: bool):
    """Push-in gland for a hole drilled in the container lid. Tube (or probe) slides through, a vent hole
    keeps the container at atmospheric pressure (sample: no vacuum; waste: the tube end stays in air = siphon break)."""
    flange_d, flange_t = 20.0, 2.4 if not probe else 7.0
    shank_d = p.lid_hole - 0.2
    shank_l = p.lid_t + 2.2
    m = zcyl(flange_d, flange_t) + zcyl(shank_d, shank_l + EPS, z=flange_t - EPS)
    # snap lip: widens 0.5 mm just past the lid, chamfered at the tip so it pushes in
    lip_z = flange_t + p.lid_t + 0.2
    m += Manifold.cylinder(1.6, (shank_d + 1.0) / 2, shank_d / 2 - 0.2, circular_segments=SEG).translate([0, 0, lip_z])
    total = max(lip_z + 1.6, flange_t + shank_l)  # top of the part: every hole below must cut through it
    # split shank (two slots) so the lip can squeeze through the hole
    m -= box(1.2, shank_d + 2, total - flange_t + EPS, z=flange_t + 0.6)
    off = 0.0 if probe else -1.2
    m -= zcyl(bore, total + 2 * EPS, off, 0, -EPS, seg=32)
    if not probe:
        m -= zcyl(1.6, total + 2 * EPS, 3.1, 0, -EPS, seg=16)  # vent
    else:
        m -= zcyl(1.6, total + 2 * EPS, 0, 6.2, -EPS, seg=16)  # vent
        # radial M3 set screw + nut trap in the thick flange, presses on the probe's sheath
        m -= xcyl(p.m3_clear, flange_d, 0, 0, flange_t / 2, seg=24)
        m -= box(p.nut_t, p.nut_af, flange_t / 2 + p.nut_af / 2 + EPS, x=bore / 2 + 2.6, z=flange_t / 2 - p.nut_af / 2)
    # installed: flange on top of the lid, shank down -> flip
    return m


def build_probe_rim_clip(p: Params):
    """Hooks over a container rim (no lid); a vertical sleeve holds the DS18B20 in the water. The sleeve is as
    long as the hook's legs so both start on the bed (no floating island); the M3 set screw's nut sits in a boss
    outside the sleeve with >= 1.2 mm of plastic between the nut and the bore."""
    gap = p.cont_rim_t + 0.2
    leg, top, wall, w = 14.0, 3.0, 2.4, 14.0
    sleeve_l = leg + top
    hook = rect2(-wall, -leg, gap + wall, top) - rect2(0, -leg - 1, gap, 0)
    m = profile_x(hook, w)
    # sleeve on the inner side (y < 0 is inside the container), overlapping the inner leg by 1.5 mm
    sd = p.probe_d + 0.4
    so = sd + 2 * 2.4
    sy = -wall - so / 2 + 1.5
    z0 = top - sleeve_l
    m += zcyl(so, sleeve_l, 0, sy, z0)
    # boss for the set screw on the far side of the sleeve
    nut_c = sy - sd / 2 - 1.2 - p.nut_t / 2  # nut centre: 1.2 mm wall to the bore
    boss_y0 = nut_c - p.nut_t / 2 - 1.6
    zc = top - 6.0
    m += box(10.0, (sy - 1.0) - boss_y0, top - (zc - 5.0), y=(boss_y0 + sy - 1.0) / 2, z=zc - 5.0)
    m -= zcyl(sd, sleeve_l + 2, 0, sy, z0 - 1)
    m -= ycyl(p.m3_clear, sy - boss_y0 + 1, 0, boss_y0 - 0.5, zc, seg=24)
    m -= box(p.nut_af, p.nut_t, top - zc + p.nut_af / 2 + 1, y=nut_c, z=zc - p.nut_af / 2)
    lo, hi = bbox(m)
    return m.translate([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])


# --------------------------------------------------------------------------------------------------
# camera: ESP32-CAM adapter for the holder's plate, tablet shelf
# --------------------------------------------------------------------------------------------------
def esp_mount_xy(p: Params):
    """Slot centres on the holder plate's 10 mm M3 grid (installed coordinates = plate coordinates)."""
    return [(sx * 10.0, sy * 10.0) for sx in (-1, 1) for sy in (-1, 1)]


def build_esp32cam_adapter(p: Params):
    """Sits on top of the camera holder's plate. The board slides lens-down into two rails; the lens looks
    through the plate's Ø22 window. Slots let the adapter move +-5 mm along x to centre the lens."""
    t = 3.0
    ax, ay = 50.0, 42.0
    m = rbox(ax, ay, t, r=3)
    # rails along x, gripping the board's long edges
    z_pcb = t + p.esp_stack_h
    slot_h = p.esp_pcb_t + 0.3
    rail_top = z_pcb + slot_h + 1.6
    inner = p.esp_w + 0.4
    back = 1.6  # rail wall behind the groove
    for sy in (-1, 1):
        y_in, y_out = p.esp_w / 2 - p.esp_grip, p.esp_w / 2 + 0.3 + back  # lips reach esp_grip over the board's edge
        rail = box(p.esp_l + 4, y_out - y_in, rail_top, y=sy * (y_in + y_out) / 2)
        g0, g1 = y_in - 1.0, p.esp_w / 2 + 0.3
        rail -= box(p.esp_l + 6, g1 - g0, slot_h, y=sy * (g0 + g1) / 2, z=z_pcb)  # groove the PCB edge slides in
        m += rail
    # end stop at -x (board slides in from +x)
    m += box(2.4, inner + 6, z_pcb, x=-(p.esp_l / 2 + 1.2 + 0.3))
    # window for the lens (allows the lens to be off-centre by a few mm) and cable-tie holes at the open end
    m -= rbox(24, 14, t + 2 * EPS, r=3, x=p.esp_lens_dx, z=-EPS)
    for sy in (-1, 1):
        m -= zcyl(2.6, t + 2 * EPS, p.esp_l / 2 - 3, sy * 6.0, -EPS, seg=16)
    for sy in (-1, 1):
        m -= Manifold.hull(zcyl(p.m3_clear, t + 2, -15, sy * 10.0, -1, seg=24) + zcyl(p.m3_clear, t + 2, -5, sy * 10.0, -1, seg=24))
        m -= Manifold.hull(zcyl(p.m3_clear, t + 2, 5, sy * 10.0, -1, seg=24) + zcyl(p.m3_clear, t + 2, 15, sy * 10.0, -1, seg=24))
    # The rails run over the slots: cut screw access through the rails above each slot
    for sx in (-10.0, 10.0):
        for sy in (-1, 1):
            m -= Manifold.hull(zcyl(7.0, rail_top + 1, sx - 5, sy * 10.0, t, seg=24) + zcyl(7.0, rail_top + 1, sx + 5, sy * 10.0, t, seg=24))
    return m


def build_tablet_leg(p: Params, kind: str, h: float):
    """Stackable square legs for a tablet shelf: foot (screws down), spacer, top (carries the shelf board corner)."""
    c, pg, ph, cl = p.leg_col, p.peg, p.peg_h, p.peg_clear
    if kind == "foot":
        m = rbox(34, 34, 4, r=4) + box(c, c, h, z=EPS)
        for x, y in ((-12, -12), (12, 12)):
            m -= m3_cb(p, x, y, 4.0, cb_depth=None)
        m += box(pg, pg, ph, z=h)
        return m
    if kind == "spacer":
        m = box(c, c, h) - box(pg + cl, pg + cl, ph + 0.4, z=-EPS)
        m += box(pg, pg, ph, z=h - EPS)
        return m
    # top: socket below, a 45-degree flare up to a 40 x 40 support (no flat overhang), an L-lip that locates the
    # board's corner, M3 through the board. h is the straight part; the flare adds 17 mm.
    sup_t = 4.0
    flare = 17.0
    m = box(c, c, h + EPS)
    m += Manifold.hull(box(c, c, EPS, z=h) + rbox(40, 40, EPS, r=3, x=6, y=6, z=h + flare))
    m -= box(pg + cl, pg + cl, ph + 0.4, z=-EPS)
    h = h + flare
    m += rbox(40, 40, sup_t, r=3, x=6, y=6, z=h - EPS)
    lip_h = p.board_t * 0.8
    m += box(40, 3, lip_h + EPS, x=6, y=-14 + 1.5, z=h + sup_t - EPS)
    m += box(3, 40, lip_h + EPS, x=-14 + 1.5, y=6, z=h + sup_t - EPS)
    m -= zcyl(p.m3_clear, sup_t + 2 * EPS, 14, 14, h - EPS, seg=24)
    return m


def build_tablet_stop(p: Params):
    """L-shaped stop screwed onto the shelf board through slots; two of them put the tablet back in place."""
    t, h = 3.0, 6.0
    m = box(50, 12, t, x=19, y=0) + box(12, 50, t, x=0, y=19)
    m += box(50, 3, t + h, x=19, y=-4.5) + box(3, 50, t + h, x=-4.5, y=19)
    for (x0, y0, x1, y1) in ((24, 1.5, 36, 1.5), (1.5, 24, 1.5, 36)):
        m -= Manifold.hull(zcyl(p.m3_clear, t + 2, x0, y0, -1, seg=24) + zcyl(p.m3_clear, t + 2, x1, y1, -1, seg=24))
    lo, hi = bbox(m)
    return m.translate([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0])


# --------------------------------------------------------------------------------------------------
# light: LED panel corners, diffuser frame, cabinet
# --------------------------------------------------------------------------------------------------
def build_corner_locator(p: Params, leg=30.0, wall=3.0, h=7.0, ear=True):
    """L-shaped low wall; its inside corner is at the origin, the panel (or the cabinet) sits in x>0, y>0."""
    m = box(leg + wall, wall, h, x=(leg - wall) / 2, y=-wall / 2) + box(wall, leg + wall, h, x=-wall / 2, y=(leg - wall) / 2)
    holes = []
    if ear:
        for (x, y) in ((leg * 0.6, -wall - 6.0), (-wall - 6.0, leg * 0.6)):
            if abs(x) > abs(y):  # ear beside wall A (offset in -y): join it to that wall
                anchor = box(12, wall / 2, 3, x=x, y=-wall * 0.75)
            else:
                anchor = box(wall / 2, 12, 3, x=-wall * 0.75, y=y)
            e = Manifold.hull(zcyl(12, 3, x, y) + anchor)
            m += e
            m -= m3_cb(p, x, y, 3.0)
            holes.append((x, y))
    return m, holes


def build_diffuser_frame(p: Params):
    """Thin frame the size of the holder base; diffusing paper (tracing/baking paper, 1-2 sheets) is taped on.
    It goes between the LED panel and the holder base."""
    hp = p.holder()
    yc = (hp.base_y0 + hp.base_y1) / 2
    fx, fy = hp.base_x - 2, (hp.base_y1 - hp.base_y0) - 2
    m = rbox(fx, fy, 1.2, r=3, y=yc)
    m -= rbox(70, 34, 1.2 + 2 * EPS, r=2, z=-EPS)  # centred on the optical axis (x = y = 0)
    # flat on purpose: the holder base sits on the whole frame, so any rim would tilt or lift it
    return m.translate([0, -yc, 0]), yc


def build_cab_corner_top(p: Params):
    """Outside 3-way corner angle for the top corners: three 2 mm skins that cover the board edges (light-tight),
    one M3 hole per face (screw + nut through the board, or double-sided tape). Origin = outer corner,
    cabinet at x, y > 0, below z = S (installed: sits on the corner, z = 0 at its lowest face)."""
    w, S = p.cab_skin, p.cab_leg + p.cab_skin
    m = box(S, S, S, x=S / 2, y=S / 2) - box(S, S, S, x=w + S / 2, y=w + S / 2, z=-w)
    m -= xcyl(p.m3_clear, w + 2, -1, S * 0.55, S * 0.45, seg=24)
    m -= ycyl(p.m3_clear, w + 2, S * 0.55, -1, S * 0.45, seg=24)
    m -= zcyl(p.m3_clear, w + 2, S * 0.55, S * 0.55, S - w - 1, seg=24)
    return m


def build_cab_edge_clip(p: Params, h=40.0):
    """Outside angle for a vertical edge (two holes per leg)."""
    w, S = p.cab_skin, p.cab_leg + p.cab_skin
    prof = rect2(0, 0, S, S) - rect2(w, w, S + 1, S + 1)
    m = Manifold.extrude(prof, h)
    for z in (h * 0.25, h * 0.75):
        m -= xcyl(p.m3_clear, w + 2, -1, S * 0.55, z, seg=24)
        m -= ycyl(p.m3_clear, w + 2, S * 0.55, -1, z, seg=24)
    return m


def build_cab_grommet(p: Params):
    """Plug for a 46 x 20 mm notch cut into the bottom edge of the cabinet's back board: three tube slots and
    one cable slot, all open at the bottom so tubes and cables don't have to be disconnected. Installed: the board
    is the x-z plane at y in [0, board_t], the flange covers the notch from outside (y < 0)."""
    fl_t = 2.0
    m = box(58.0, fl_t, 26.0, y=-fl_t / 2) + box(45.6, p.board_t + EPS, 19.6, y=p.board_t / 2 - EPS)
    ytot = p.board_t + fl_t + 2
    for x in (-17.0, -9.0, -1.0):
        m -= ycyl(p.tube_od + 0.4, ytot + 2, x, -fl_t - 2, 5.5, seg=32)
        m -= box(p.tube_od * 0.8, ytot + 2, 5.5, x=x, y=p.board_t / 2 - fl_t / 2, z=-EPS)
    m -= box(11.0, ytot + 2, 7.0, x=13.0, y=p.board_t / 2 - fl_t / 2, z=-EPS)  # camera / sensor cables
    return m


# --------------------------------------------------------------------------------------------------
# scale target and alternative flow cell
# --------------------------------------------------------------------------------------------------
def apparent_mid_above_frame_bottom(p: Params, depth):
    """Height above the cell frame's bottom face of the plane a dry target must sit at to look like the
    chamber's mid-depth seen through the top slide and the water (paraxial: lateral scale unchanged,
    apparent depth = real depth / n)."""
    c = flow_cell.Params(chamber_depth=depth)
    glass_top = c.thickness  # the top slide is flush with the frame top when 1.1 mm thick
    return glass_top - p.glass_t / p.n_glass - (depth / 2) / p.n_water


def build_scale_target(p: Params, depth):
    """Dummy cell: same outline as the v2 frame, drops between the holder's stops. Its top face is at the
    chamber's apparent mid-depth. Four backlit holes at exactly 40.0 x 10.0 mm give mm/px."""
    c = flow_cell.Params(chamber_depth=depth)
    hp = p.holder(depth)
    # the real cell stands on its bottom slide: frame bottom = base top + glass_t
    top = hp.glass_t + apparent_mid_above_frame_bottom(p, depth)
    m = rbox(c.frame_l, c.frame_w, top, r=1.0)
    m -= rbox(c.frame_l - 8, c.frame_w - 8, top - 1.2, r=2, z=-EPS)  # hollow underneath, 1.2 mm top skin
    m += box(c.frame_l - 8 + EPS, 3.0, top - 1.2 + EPS, y=-8.0) + box(c.frame_l - 8 + EPS, 3.0, top - 1.2 + EPS, y=8.0)
    for x in (-20.0, 20.0):
        for y in (-5.0, 5.0):
            m -= zcyl(2.0, top + 2 * EPS, x, y, -EPS, seg=32)
    m -= zcyl(1.0, top + 2 * EPS, 0, 0, -EPS, seg=16)  # centre mark = optical axis
    # finger notches at the long sides (clear of the ears' positions)
    for sy in (-1, 1):
        m -= zcyl(10, top + 2, 0, sy * (c.frame_w / 2 + 3), -1)
    return m, top


def build_flow_cell_alt(p: Params, depth):
    """v2 cell with the printed barbs replaced by end bosses carrying vertical M5 sockets for ready-made
    plastic hose fittings. Everything else (chamber, mesh slots, groove, ears, clamp) is the v2 model."""
    c = flow_cell.Params(chamber_depth=depth)
    cell = flow_cell.build(c)
    half = c.frame_l / 2
    cell = cell ^ box(c.frame_l, 200, 50, z=-1)  # cut the printed barbs off
    for side, z_bore in ((-1, c.inlet_z), (1, c.outlet_z)):
        x_sock = side * (half + p.boss_l / 2)
        boss = rbox(p.boss_l + 2, p.boss_w, p.boss_h, r=2.5, x=side * (half + p.boss_l / 2 - 1))
        # bore from the frame to the socket axis only (it must not break out of the boss's end face)
        boss -= xcyl(c.bore_d, p.boss_l / 2 + 2, half - 2 if side > 0 else x_sock, 0, z_bore)
        boss -= zcyl(p.fit_tap_d, p.fit_depth + EPS, x_sock, 0, p.boss_h - p.fit_depth)
        boss -= zcyl(c.bore_d, p.boss_h, x_sock, 0, z_bore - c.bore_d / 2)  # pilot down to the bore
        cell += boss
    # re-open the bores inside the frame where the boss overlapped
    for side, z_bore in ((-1, c.inlet_z), (1, c.outlet_z)):
        x0 = -half - p.boss_l / 2 if side < 0 else half - 6
        cell -= xcyl(c.bore_d, 6 + p.boss_l / 2, x0, 0, z_bore)
    return cell, c


# --------------------------------------------------------------------------------------------------
# assemble the catalogue
# --------------------------------------------------------------------------------------------------
def build_all(p: Params):
    parts = []
    T = Part

    m = build_pump_cradle(p)
    pads = pump_pad_xy(p)
    cx = sum(pump_cradle_layout(p)[::2]) / 2
    parts.append(T("pump_cradle", "pompa", "Pompa beşiği (Kamoer NKP-DC-S10)", m, needs=["M01", "M02", "M03", "M05"],
                   seat="4 kauçuk ped üstünde, pump_seat içinde serbest (vida yok)",
                   hardware="2 × kablo bağı 3,6 mm (motoru V'lere bağlar), 4 × kauçuk ped",
                   print_notes="Plaka tablada, destek yok; V yüzeyleri 45°",
                   accept="Motor iki V'ye de oturur, kafa ön V'ye dayanır, kafa alt kenarı plakaya ≥ 3 mm boşlukla kalır, "
                          "pompa çalışırken beşik devrilmez/yürümez",
                   extra=dict(pads=[(round(x - cx, 2), y) for x, y in pads],
                              motor_axis_z_for_d=lambda_axis_table(p))))
    seat, seat_holes, seat_xy = build_pump_seat(p)
    parts.append(T("pump_seat", "pompa", "Pompa ped yuvası (25 mm yükselti, tepsi içi)", seat, needs=["M03", "M04", "M05"],
                   seat="tepsi tabanına oturur; altında 4 kaymaz ped yuvası (aynı ped) — tepsi delinmez. İsteğe bağlı 2 × M3 "
                        "delik taban levhası için",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3 (isteğe bağlı)") for x, y in seat_holes],
                   hardware="4 + 4 kauçuk ped (üstte beşik, altta kaymaz)",
                   print_notes="Taban tablada, sütunlar ve köşe direkleri yukarı, destek yok",
                   accept="Beşik pedlerin üstünde hiçbir direğe değmeden durur (her yanda ~2,5 mm boşluk); elle sarsınca "
                          "direğe çarpar ama çıkmaz; dolu tepside yüzmez/kaymaz",
                   extra=dict(outer_xy=[round(v, 1) for v in seat_xy], riser=p.seat_riser)))

    vb = build_valve_base(p)
    parts.append(T("valve_base", "valf", "Modüler valf tabanı (M3 ızgara, 20 mm bacak)", vb, print_rot=(180, 0, 0),
                   status="numune-basilabilir", needs=["M05"],
                   seat="tepsi içinde 4 bacak üstünde (bacak altında kaymaz ped yuvası)",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3, somun alttan altıgen yuvaya") for x, y in valve_grid_xy(p)],
                   hardware="Kullanılan ızgara deliği başına 1 × M3 somun + 1 × M3 × 8–10 vida",
                   print_notes="Ters basılır (plaka yüzü tablada, bacaklar yukarı); somun yuvaları üstte açık, destek yok",
                   accept="M3 somun yuvaya elle oturur ve dönmez; adaptör vidası sıkılınca somun düşmez"))
    va, _ = build_valve_v_adapter(p)
    parts.append(T("valve_v_adapter", "valf", "Valf adaptörü: V-blok (yuvarlak gövde Ø10–32)", va, needs=["M06"],
                   seat="valve_base üstüne 2 × M3 (oluklu, ±5 mm kaydırılabilir)",
                   hardware="2 × M3 × 10 + 2 × somun (tabanda), 2 × kablo bağı",
                   print_notes="Plaka tablada, destek yok",
                   accept="Valf gövdesi iki V'ye oturur, kablo bağıyla sallanmaz; portlar adaptörden taşar"))
    vs = build_valve_strap_adapter(p)
    parts.append(T("valve_strap_adapter", "valf", "Valf adaptörü: düz plaka + kablo bağı (köşeli gövde)", vs, needs=["M06"],
                   seat="valve_base üstüne 2 × M3", hardware="2 × M3 × 8 + 2 × somun, 2 × kablo bağı",
                   print_notes="Plaka tablada, destek yok", accept="Köşeli gövde raylar arasında kare durur"))

    c1, h1 = build_tube_clip(p, 1)
    parts.append(T("tube_clip_1", "hortum", "Hortum klipsi, tekli (3 × 5 mm silikon)", c1, qty=6, print_rot=(0, -90, 0),
                   status="numune-basilabilir", needs=["M07"], seat="taban levhasına / yükseltiye 2 × M3 (veya çift taraflı bant)",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3") for x, y in h1],
                   hardware="2 × M3 × 8 + somun (ya da çift taraflı köpük bant)",
                   print_notes="Hortum ekseni dik basılır (halka katman katman değil, katman içinde; kırılma riski düşük, denenmedi)",
                   accept="5 mm hortum parmakla takılır, kendi ağırlığıyla düşmez, hortum ezilmez (akış darbesi değişmez)"))
    c3, h3 = build_tube_clip(p, 3)
    parts.append(T("tube_clip_3", "hortum", "Hortum klipsi, üçlü tarak", c3, qty=2, print_rot=(0, -90, 0),
                   status="numune-basilabilir", needs=["M07"], seat="taban levhasına 2 × M3",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3") for x, y in h3],
                   hardware="2 × M3 × 8 + somun", print_notes="tekli ile aynı",
                   accept="Üç hortum yan yana, birbirine değmeden"))
    ce = build_tube_clip_edge(p)
    parts.append(T("tube_clip_edge", "hortum", "Hortum klipsi, tepsi kenarına geçmeli", ce, qty=4, print_rot=(0, -90, 0),
                   needs=["M07", "M08"], seat="tepsi duvarının üst kenarına bastırılarak takılır (delik yok)",
                   print_notes="Profil dik basılır", accept="Kenara sıkı oturur, hortum dışarıdan geçer, elle çekince kaymaz"))

    col, col_holes = build_container_collar(p)
    parts.append(T("container_collar", "kaplar", "Numune / atık kabı yuvası (bilezik)", col, qty=2, needs=["M09"],
                   seat="tepsi tabanı veya taban levhası; 3 × M3 kulak isteğe bağlı",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3 (isteğe bağlı)") for x, y in col_holes],
                   hardware="(isteğe bağlı) 3 × M3 × 8 + somun",
                   print_notes="Tablada, destek yok", accept="Kap bileziğe zorlamadan girer ve dik çıkar; yanlara 1 mm'den fazla oynamaz",
                   extra=dict(container_d=p.cont_d)))
    lg = build_lid_gland(p, p.tube_od + 0.3, probe=False)
    parts.append(T("lid_tube_gland", "kaplar", "Kapak hortum geçişi (havalandırma delikli)", lg, qty=2, print_rot=(0, 0, 0),
                   needs=["M07", "M10"], seat="kapakta Ø10 mm delik; flanş kapağın üstünde",
                   print_notes="Flanş tablada, destek yok",
                   accept="Kapağa tık diye oturur; hortum elle kaydırılır ama kendi kendine kaymaz; havalandırma deliği açık",
                   extra=dict(lid_hole=p.lid_hole)))
    pg = build_lid_gland(p, p.probe_d + 0.4, probe=True)
    parts.append(T("probe_lid_gland", "kaplar", "DS18B20 prob tutucu (kapak geçişi, M3 sıkma vidalı)", pg, needs=["M10", "M12"],
                   seat="numune kabı kapağında Ø10 mm delik", hardware="1 × M3 × 8 + 1 × somun (sıkma vidası)",
                   print_notes="Flanş tablada, destek yok",
                   accept="Prob istenen derinlikte sıkma vidasıyla durur; vida kabloyu değil çelik kılıfı sıkar"))
    rc = build_probe_rim_clip(p)
    parts.append(T("probe_rim_clip", "kaplar", "DS18B20 prob tutucu (kapaksız kap kenarı klipsi)", rc, needs=["M11", "M12"],
                   seat="kap ağzına geçer", hardware="1 × M3 × 10 + 1 × somun", print_notes="Kanca yukarı, destek yok",
                   accept="Prob suyun içinde, kap dibine değmeden durur"))

    ea = build_esp32cam_adapter(p)
    parts.append(T("esp32cam_adapter", "kamera", "ESP32-CAM OV5640 adaptörü (kamera tutucu plakasına)", ea,
                   needs=["M13", "M14", "M15"], seat="camera-holder taşıyıcı plakasının ÜSTÜ; 2–4 × M3, oluklar ±5 mm",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3 × 10 + somun, oluk x yönünde ±5") for x, y in esp_mount_xy(p)],
                   hardware="2–4 × M3 × 10 + somun, 1 kablo bağı (kartı raylarda tutar)",
                   print_notes="Plaka tablada; raylardaki oluk 0,8 mm çıkıntı, destek yok",
                   accept="Kart raylara kayarak girer, lehimlere/bileşenlere değmez, lens plakanın penceresinden bakar ve "
                          "görüntüde hazne ortalanır"))
    for kind, h, q in (("foot", 20.0, 4), ("spacer", 40.0, 4), ("spacer", 20.0, 4), ("spacer", 10.0, 4), ("top", 10.0, 4)):
        lm = build_tablet_leg(p, kind, h)
        pid = f"tablet_leg_{kind}" + (f"_{int(h)}" if kind == "spacer" else "")
        parts.append(T(pid, "kamera", f"Tablet rafı ayağı: {kind} ({h:.0f} mm)", lm, qty=q,
                       status="numune-basilabilir" if kind != "top" else "olcum-bekliyor",
                       needs=[] if kind != "top" else ["M18"],
                       seat="üst üste geçmeli; ayak taban levhasına 2 × M3" if kind == "foot" else "üst üste geçmeli",
                       holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3") for x, y in ((-12, -12), (12, 12))] if kind == "foot" else [],
                       print_notes="Dik, destek yok", accept="Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)"))
    ts = build_tablet_stop(p)
    parts.append(T("tablet_stop", "kamera", "Tablet konum durdurucu (L)", ts, qty=2, needs=["M16"],
                   seat="raf levhasına M3 (oluklu)", hardware="2 × M3 × 12 + somun her biri",
                   print_notes="Tablada", accept="Tablet iki durdurucuya dayandığında lens raf deliğinin ortasında"))

    lc, lch = build_corner_locator(p)
    parts.append(T("led_corner", "isik", "LED panel köşe yuvası", lc, qty=4, status="numune-basilabilir", needs=["M19"],
                   seat="taban levhasına 2 × M3; iç köşesi panelin köşesine, ölçülen panele göre yerleştirilir",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3") for x, y in lch],
                   hardware="2 × M3 × 8 + somun her biri", print_notes="Tablada",
                   accept="Panel 4 köşe arasında ≤ 1 mm oynar; USB kablosu köşelere takılmaz"))
    df, yc = build_diffuser_frame(p)
    parts.append(T("diffuser_frame", "isik", "Difüzör çerçevesi (aydınger/yağlı kâğıt)", df, status="numune-basilabilir",
                   seat="LED panelin üstü, kamera tutucu tabanının altı; pencere optik eksende",
                   hardware="1–2 kat aydınger kâğıdı, bant",
                   print_notes="Tablada, 0,2 mm katman", accept="Kâğıt düz durur; kamerada panelin LED noktaları görünmez",
                   extra=dict(optical_axis_y=round(-yc, 2), note="Hücreyi 1,2 mm yükseltir: mm/px kalibrasyonunu çerçeve takılıyken yapın")))
    ct = build_cab_corner_top(p)
    parts.append(T("cab_corner_top", "isik", "Işık kabini üst köşe açısı (3 yönlü, dıştan)", ct, qty=4, print_rot=(180, 0, 0),
                   status="numune-basilabilir", needs=["M18"], seat="kabin üst köşelerinin dışı",
                   hardware="3 × M3 + somun (vida boyu = levha + 2 mm + somun) ya da çift taraflı bant",
                   print_notes="Üst yüz tablada, duvarlar dik, destek yok", accept="Köşe 90°, kenarlardan ışık sızmaz"))
    ec = build_cab_edge_clip(p)
    parts.append(T("cab_edge_clip", "isik", "Işık kabini dikey kenar açısı (dıştan, 40 mm)", ec, qty=8,
                   status="numune-basilabilir", needs=["M18"], seat="her dikey kenara 2 adet (alt ve orta)",
                   hardware="4 × M3 + somun ya da bant", print_notes="Profil tablada", accept="Kenar 90°"))
    cf, cfh = build_corner_locator(p, leg=25, wall=3, h=6)
    parts.append(T("cab_foot", "isik", "Işık kabini konum ayağı (kabin üstten geçer)", cf, qty=4, status="numune-basilabilir",
                   needs=["M19"], seat="taban levhasına / tepsiye (bant); kabin iç köşesi bunun dışına oturur",
                   holes=[dict(x=x, y=y, d=p.m3_clear, screw="M3") for x, y in cfh],
                   print_notes="Tablada", accept="Kabin kaldırılıp konunca aynı yere oturur"))
    cg = build_cab_grommet(p)
    parts.append(T("cab_grommet", "isik", "Işık kabini hortum/kablo geçişi", cg, print_rot=(90, 0, 0), needs=["M07", "M18"],
                   seat="arka levhanın alt kenarında 46 × 20 mm çentik", print_notes="Dış flanş tablada",
                   accept="3 hortum + kamera kablosu sökülmeden geçer, kabin içinden bakınca ışık sızmaz"))

    for depth in (4.0, 5.0):
        st, top = build_scale_target(p, depth)
        parts.append(T(f"scale_target_d{depth:.0f}", "kalibrasyon", f"Ölçek referansı ({depth:.0f} mm hücre yerine)", st,
                       print_rot=(180, 0, 0), status="numune-basilabilir", needs=["M21"],
                       seat="kamera tutucu tabanındaki hücre durdurucularının arasına (hücre çıkarılınca)",
                       print_notes="Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar",
                       accept="Delik merkezleri arası kumpasla 40,0 ± 0,1 mm ve 10,0 ± 0,1 mm; durdurucular arasında oynamadan durur",
                       extra=dict(top_above_holder_base=round(top, 2), hole_pitch=[40.0, 10.0],
                                  apparent_mid_above_frame_bottom=round(apparent_mid_above_frame_bottom(p, depth), 3))))
        fc_alt, c = build_flow_cell_alt(p, depth)
        parts.append(T(f"flow_cell_alt_d{depth:.0f}", "akis-hucresi", f"Alternatif akış hücresi, hazır M5 bağlantılı ({depth:.0f} mm)",
                       fc_alt, material="PETG (PLA yalnız deneme)", needs=["M20"],
                       seat="kamera tutucu tabanında v2 hücreyle aynı yer; v2 kelepçesi ve camları aynen",
                       hardware="2 × M5 plastik hortum bağlantısı (3 mm hortum) + her birine M5 O-ring/conta (M5 dişi tek başına sızdırmaz) "
                                "ya da PTFE bant; v2 ile aynı 4 × M3 × 8",
                       print_notes="v2 gibi alt yüz tablada; dikey soketler destek istemez",
                       accept="v2 hücreyle aynı sızdırmazlık ve 48 sa testleri + bağlantı 5 dk 20 cm su sütununda sızdırmaz",
                       extra=dict(socket="M5, Ø4.2 kılavuz deliği, 6 mm derin",
                                  socket_x=round(c.frame_l / 2 + p.boss_l / 2, 2))))
    return parts


def lambda_axis_table(p: Params):
    return {str(int(d)): round(pump_axis_z(p, d), 1) for d in (20, 24, 28, 32, 36)}


# --------------------------------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------------------------------
def check_all(p: Params, parts):
    for part in parts:
        for name, m in (("installed", part.solid), ("print", part.print_solid())):
            t = to_trimesh(m)
            assert t.is_watertight and t.is_volume, f"{part.id} ({name}) is not a closed solid"
        assert len(part.solid.decompose()) == 1, f"{part.id} falls apart into {len(part.solid.decompose())} pieces"
        lo, hi = bbox(part.print_solid())
        size = hi - lo
        assert size[0] <= 220 and size[1] <= 220 and size[2] <= 250, f"{part.id} {size} does not fit a 220x220x250 printer"
        lo_i, _ = bbox(part.solid)
        assert abs(lo_i[2]) < 1e-6, f"{part.id}: installed part must start at z = 0"
        for h in part.holes:
            assert not is_solid_at(part.solid, (h["x"], h["y"], 0.5)) or part.id == "valve_base", \
                f"{part.id}: mount hole at ({h['x']}, {h['y']}) is blocked"
    by = {q.id: q for q in parts}

    # pump: cradle pads match the seat pillars; nothing rigid touches; head clears the plate for the placeholder
    seat = by["pump_seat"].solid
    cradle = by["pump_cradle"].solid.translate([0, 0, cradle_z(p)])
    assert (seat ^ cradle).volume() < 1e-6, "pump cradle touches the seat (vibration short-circuit)"
    for x, y in by["pump_cradle"].extra["pads"]:
        assert is_solid_at(seat, (x, y, p.seat_riser - p.pad_t - 0.3)), "pad pillar missing under a cradle pad"
    for d in (18.0, 40.0):
        contact = p.v_apex_z + (d / 2) / math.sqrt(2) * 1.0  # contact height of a round body in a 90 degree V
        assert contact < p.v_apex_z + p.v_depth, f"V-block too shallow for a Ø{d:.0f} motor"
    axis = pump_axis_z(p, p.pump_motor_d)
    head_clear = axis - p.pump_head_h / 2 - p.cradle_t
    assert head_clear >= 2.0, f"pump head would hit the cradle plate (clearance {head_clear:.1f} mm): raise v_apex_z"
    assert p.pump_motor_len >= p.vblock_span, "motor shorter than the V-block span"
    # placeholder pump body on the cradle must not touch the seat's posts (that would bridge the pads)
    x0, xf, x1 = pump_cradle_layout(p)
    cx = (x0 + x1) / 2
    zc = cradle_z(p)
    az = zc + axis
    ghost = xcyl(p.pump_motor_d, p.pump_motor_len, xf - cx - p.pump_motor_len, 0, az, seg=40)
    ghost += box(p.pump_head_len, p.pump_head_w, p.pump_head_h, x=xf - cx + p.pump_head_len / 2, z=az - p.pump_head_h / 2)
    assert (ghost ^ seat).volume() < 1e-6, "pump body (placeholder size) touches the seat posts"
    assert (ghost ^ by["pump_cradle"].solid.translate([0, 0, zc])).volume() < 1.0, "pump head collides with the cradle"

    # valve adapters' slots land on base grid holes
    grid = {(round(x, 3), round(y, 3)) for x, y in valve_grid_xy(p)}
    for gx in (-p.valve_grid, 0.0, p.valve_grid):
        for sy in (-1, 1):
            assert (gx, sy * p.valve_grid) in grid, "adapter slot rows (y = +-grid) have no nut trap to land on"

    # tube clip: opening narrower than the tube, ring larger than the tube
    assert p.clip_open * p.tube_od < p.tube_od - 1.0, "clip opening too wide to hold the tube"

    # ESP32-CAM adapter on the holder's carriage plate: slots over real plate holes, lens on axis, no overlap
    hp = p.holder()
    carriage = camera_holder.build_carriage(hp)
    for x, y in esp_mount_xy(p):
        assert not is_solid_at(carriage, (x, y, hp.arm_t / 2)), f"no hole in the holder plate under the adapter at ({x}, {y})"
    ea = by["esp32cam_adapter"].solid.translate([0, 0, hp.arm_t])
    assert (ea ^ carriage).volume() < 1e-6, "ESP32-CAM adapter overlaps the carriage"
    assert not is_solid_at(ea, (0, 0, hp.arm_t + 1.5)), "adapter window blocks the optical axis"
    lo, hi = bbox(by["esp32cam_adapter"].solid)
    assert hi[0] - lo[0] <= hp.plate_x + 1 and hi[1] - lo[1] <= hp.plate_y, "adapter overhangs the plate"
    # Adapter at the lowest carriage position does not hit the cell's clamp
    low, _ = hp.distance_range()
    cell = camera_holder.cell_assembly(hp)
    assert (ea.translate([0, 0, hp.object_z + low]) ^ cell).volume() < 1e-6, "adapter hits the cell at the lowest position"

    # scale targets sit between the stops like the cell and don't hit the base
    for depth in (4.0, 5.0):
        hpd = p.holder(depth)
        base = camera_holder.build_base(hpd)
        st = by[f"scale_target_d{depth:.0f}"].solid.translate([0, 0, hpd.base_t])
        assert (st ^ base).volume() < 1e-6, "scale target collides with the holder base"
        for x in (-20.0, 20.0):
            assert not is_solid_at(st, (x, 5.0, hpd.base_t + 1.0)), "target hole not open"
        assert not is_solid_at(base, (20.0, 5.0, hpd.base_t / 2)), "target hole not over the light window"
        alt = by[f"flow_cell_alt_d{depth:.0f}"].solid
        c = flow_cell.Params(chamber_depth=depth)
        placed = alt.translate([0, 0, hpd.cell_z0])
        assert (placed ^ base).volume() < 1e-6, "alternative cell collides with the holder base"
        clamp = flow_cell.build_clamp(c).translate([0, 0, c.thickness])
        assert (alt ^ clamp).volume() < 1e-6, "alternative cell collides with the v2 clamp"
        half = c.frame_l / 2
        sx = half + p.boss_l / 2
        for side, z in ((-1, c.inlet_z), (1, c.outlet_z)):
            for pt in ((side * sx, 0, z), (side * sx, 0, p.boss_h - 1), (side * (half - 1), 0, z), (side * (half + 3), 0, z)):
                assert not is_solid_at(alt, pt), f"alternative cell: flow path blocked at {pt}"
            assert is_solid_at(alt, (side * sx, p.fit_tap_d / 2 + 1.0, p.boss_h - 2)), "socket wall missing"
            assert is_solid_at(alt, (side * (half + p.boss_l - 0.5), 0, z)), "bore breaks out of the boss's end face"
            assert is_solid_at(alt, (side * sx, 0, 0.3)), "pilot breaks through the bottom of the boss"
        # the inside of the v2 cell is unchanged
        v2 = flow_cell.build(c) ^ box(c.frame_l - 4, 200, 50, z=-1)
        assert abs((alt ^ box(c.frame_l - 4, 200, 50, z=-1)).volume() - v2.volume()) < 0.5, "v2 frame interior changed"

    # lid glands: bore and vent go all the way through (a blind tip would block the tube / the siphon break)
    for gid, pts in (("lid_tube_gland", ((-1.2, 0), (3.1, 0))), ("probe_lid_gland", ((0, 0), (0, 6.2)))):
        g = by[gid].solid
        top = bbox(g)[1][2]
        for x, y in pts:
            for z in (0.1, top / 2, top - 0.1):
                assert not is_solid_at(g, (x, y, z)), f"{gid}: hole at ({x}, {y}) blocked at z = {z:.1f}"
    # probe rim clip: the probe bore is open over its full length and starts on the bed with the hook
    rc = by["probe_rim_clip"].solid
    assert len(rc.slice(0.05).to_polygons()) >= 3, "probe rim clip: sleeve and both hook legs must start on the bed"
    # diffuser frame window under the cavity
    df = by["diffuser_frame"].solid
    ay = by["diffuser_frame"].extra["optical_axis_y"]
    assert abs(bbox(df)[1][2] - 1.2) < 1e-6, "diffuser frame must be a flat 1.2 mm plate (the holder base rests on it)"
    assert not is_solid_at(df, (0, ay, 0.6)) and not is_solid_at(df, (24.8, ay + 7.0, 0.6)), "diffuser window does not clear the cavity"


# --------------------------------------------------------------------------------------------------
# outputs
# --------------------------------------------------------------------------------------------------
def describe(p: Params, parts):
    rows = []
    for q in parts:
        t = to_trimesh(q.print_solid())
        vol = t.volume / 1000
        lo, hi = bbox(q.solid)
        rows.append(dict(id=q.id, vol=vol, grams_solid=vol * PLA_DENSITY, size=(hi - lo).round(1).tolist(), qty=q.qty))
    return rows


def interfaces(p: Params, parts, rows):
    rv = {r["id"]: r for r in rows}
    out = dict(
        version=1,
        units="mm",
        frame="installed: origin = footprint centre, z = 0 on the seat face, +x = water flow / device right, +y = back",
        note="Placeholder dimensions are guesses until the listed measurements are taken (MEASUREMENTS). "
             "Nothing here is production-ready.",
        screws="Everything that screws to the base board uses M3 (Ø3.4 hole, nut under the board).",
        parts={},
        measurements={k: {kk: vv for kk, vv in v.items()} for k, v in MEASUREMENTS.items()},
    )
    for q in parts:
        lo, hi = bbox(q.solid)
        extra = {k: v for k, v in q.extra.items() if not callable(v)}
        out["parts"][q.id] = dict(
            title=q.title, group=q.group, stl=f"stl/{q.id}.stl", qty=q.qty, material=q.material, status=q.status,
            needs=q.needs, bbox_mm=(hi - lo).round(2).tolist(), seat=q.seat, mount_holes=q.holes,
            hardware=q.hardware, volume_cm3=round(rv[q.id]["vol"], 2), solid_pla_g=round(rv[q.id]["grams_solid"], 1),
            **extra,
        )
    hp = p.holder()
    out["assemblies"] = dict(
        camera_holder=dict(base_footprint=[hp.base_x, hp.base_y1 - hp.base_y0], base_y_range=[hp.base_y0, hp.base_y1],
                           column_top_z=hp.col_top, optical_axis="x = y = 0 of the holder base",
                           plate_distance_range=[round(v, 1) for v in hp.distance_range()]),
        light_cabinet=dict(inside=[p.cab_in_x, p.cab_in_y, p.cab_in_z],
                           outside=[p.cab_in_x + 2 * p.board_t, p.cab_in_y + 2 * p.board_t, p.cab_in_z + p.board_t],
                           outside_with_corner_angles=[p.cab_in_x + 2 * (p.board_t + p.cab_skin),
                                                       p.cab_in_y + 2 * (p.board_t + p.cab_skin), p.cab_in_z + p.board_t + p.cab_skin],
                           board_t=p.board_t, cut_list=cabinet_cut_list(p),
                           note="Five-sided hood (no bottom): lifts off for service; set down over the 4 cab_foot locators"),
        pump=dict(seat_outer_xy=by_id(parts, "pump_seat").extra["outer_xy"], riser=p.seat_riser,
                  cradle_top_z_over_floor=round(cradle_z(p) + p.v_apex_z + p.v_depth, 1),
                  motor_axis_z_over_floor={k: round(v + cradle_z(p), 1) for k, v in lambda_axis_table(p).items()}),
    )
    return out


def by_id(parts, pid):
    return next(q for q in parts if q.id == pid)


def cabinet_cut_list(p: Params):
    """Boards butt-jointed: the top lies on the four walls, front/back span the full width, sides fit between them."""
    t = p.board_t
    X, Y = p.cab_in_x + 2 * t, p.cab_in_y + 2 * t
    return [
        dict(name="tavan", qty=1, size=[X, Y]),
        dict(name="ön (kabinle birlikte kalkar)", qty=1, size=[X, p.cab_in_z]),
        dict(name="arka (alt kenarında 46 × 20 çentik)", qty=1, size=[X, p.cab_in_z]),
        dict(name="yanlar", qty=2, size=[p.cab_in_y, p.cab_in_z]),
    ]


COLORS = dict(pompa="#e59866", valf="#85c1e9", hortum="#82e0aa", kaplar="#f7dc6f", kamera="#bb8fce",
              isik="#aab7b8", kalibrasyon="#f1948a", **{"akis-hucresi": "#76d7c4"})


def render_overview(parts, path: Path, cols=6, tile=(330, 300)):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    R = _load("render", HERE / "render.py")
    n = len(parts)
    rows = math.ceil(n / cols)
    fig = plt.figure(figsize=(cols * tile[0] / 100, rows * (tile[1] + 40) / 100 + 0.5), dpi=100)
    for i, q in enumerate(parts):
        img = R.render([(to_trimesh(q.solid), COLORS.get(q.group, "#cccccc"))], elev=28, azim=-55, size=tile, margin=0.08)
        ax = fig.add_subplot(rows, cols, i + 1)
        ax.imshow(img)
        ax.set_axis_off()
        lo, hi = bbox(q.solid)
        sz = (hi - lo).round(0).astype(int)
        flag = "" if q.status == "numune-basilabilir" else "  [ölçüm bekliyor]"
        ax.set_title(f"{q.id} ×{q.qty}{flag}\n{sz[0]} × {sz[1]} × {sz[2]} mm", fontsize=8)
    fig.suptitle("AquaSentinel: eksik mekanik parçalar, kurulu yönde (tasarım; hiçbiri basılmadı)", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def render_scene(scene, path: Path, title: str, elev=24, azim=-60, size=(1300, 850), subtitle=None):
    R = _load("render", HERE / "render.py")
    img = R.render([(to_trimesh(m), c) for m, c in scene], elev=elev, azim=azim, size=size)
    R.save(img, path, title=title, subtitle=subtitle)


GHOST = "#d0d3d4"  # placeholder bodies (pump, valve, jar, panel): not real dimensions


def render_holder_kit(p: Params, parts, path: Path):
    by = {q.id: q for q in parts}
    hp = p.holder()
    pad_t = 6.0  # placeholder LED panel thickness
    z0 = pad_t + 1.2  # holder base sits on the diffuser frame on the panel
    ay = by["diffuser_frame"].extra["optical_axis_y"]
    scene = [
        (box(240, 170, pad_t, y=10), "#fdfefe"),
        (by["diffuser_frame"].solid.translate([0, -ay, pad_t]), "#d5dbdb"),
        (camera_holder.build_base(hp).translate([0, 0, z0]), "#aab7b8"),
        (by["flow_cell_alt_d4"].solid.translate([0, 0, hp.cell_z0 + z0]), "#76d7c4"),
        (flow_cell.build_clamp(hp.cell()).translate([0, 0, hp.cell_z0 + hp.cell().thickness + z0]), "#48c9b0"),
        (camera_holder.build_carriage(hp).translate([0, 0, hp.object_z + 70 + z0]), "#f5b041"),
        (by["esp32cam_adapter"].solid.translate([0, 0, hp.object_z + 70 + hp.arm_t + z0]), "#bb8fce"),
        (box(p.esp_l, p.esp_w, p.esp_pcb_t, z=hp.object_z + 70 + hp.arm_t + z0 + 3 + p.esp_stack_h), "#1d8348"),
    ]
    for (sx, sy), ang in (((1, 1), 180), ((-1, 1), 270), ((-1, -1), 0), ((1, -1), 90)):
        scene.append((by["led_corner"].solid.rotate([0, 0, ang]).translate([sx * 120, 10 + sy * 85, 0]), "#7f8c8d"))
    render_scene(scene, path, "Kamera tutucu üzerinde: LED panel (yer tutucu 240 × 170) + köşeler, difüzör çerçevesi,\n"
                 "alternatif M5 hücre + v2 kelepçe, ESP32-CAM adaptörü ve kart (koyu yeşil) 70 mm'de", elev=20, azim=-58)


def render_wet_kit(p: Params, parts, path: Path):
    """Pump on its pad seat, valve on its base, a jar in its collar, tube clips: ghost bodies are placeholders."""
    by = {q.id: q for q in parts}
    scene = []
    # pump: seat + pads + cradle + ghost motor/head
    sx0 = -110.0
    scene.append((by["pump_seat"].solid.translate([sx0, 0, 0]), "#e59866"))
    for x, y in by["pump_cradle"].extra["pads"]:
        scene.append((zcyl(p.pad_d, p.pad_t, sx0 + x, y, p.seat_riser - p.pad_t), "#2c3e50"))
    zc = cradle_z(p)
    scene.append((by["pump_cradle"].solid.translate([sx0, 0, zc]), "#dc7633"))
    x0, xf, x1 = pump_cradle_layout(p)
    cx = (x0 + x1) / 2
    az = zc + pump_axis_z(p, p.pump_motor_d)
    scene.append((xcyl(p.pump_motor_d, p.pump_motor_len, sx0 + xf - cx - p.pump_motor_len, 0, az, seg=40), GHOST))
    scene.append((box(p.pump_head_len, p.pump_head_w, p.pump_head_h, x=sx0 + xf - cx + p.pump_head_len / 2, z=az - p.pump_head_h / 2), GHOST))
    # valve
    vx = -10.0
    scene.append((by["valve_base"].solid.translate([vx, 0, 0]), "#85c1e9"))
    vz = p.valve_riser + p.valve_base_t
    scene.append((by["valve_v_adapter"].solid.translate([vx, 0, vz]), "#3498db"))
    scene.append((xcyl(22, 46, vx - 23, 0, vz + 5.5 + 11 * math.sqrt(2), seg=40), GHOST))
    # container in its collar, with a lid gland and the probe gland
    jx = 100.0
    scene.append((by["container_collar"].solid.translate([jx, 0, 0]), "#f7dc6f"))
    scene.append((zcyl(p.cont_d, 80, jx, 0, 0.2, seg=64), "#eaf2f8"))
    scene.append((by["lid_tube_gland"].solid.rotate([180, 0, 0]).translate([jx - 15, 0, 80 + 8.3]), "#f4d03f"))
    scene.append((by["probe_lid_gland"].solid.rotate([180, 0, 0]).translate([jx + 18, 0, 80 + 13]), "#f4d03f"))
    # tube clips on the floor between
    scene.append((by["tube_clip_3"].solid.translate([45, -60, 0]), "#82e0aa"))
    scene.append((by["tube_clip_1"].solid.translate([-60, -60, 0]), "#82e0aa"))
    render_scene(scene, path, "Islak bölge parçaları: pompa beşiği pedler üstünde (ped yuvası 25 mm), valf tabanı + V adaptör, "
                 "kap yuvası + kapak geçişleri, hortum klipsleri\nAçık gri gövdeler yer tutucudur (pompa, valf, kap ölçülmedi)",
                 elev=24, azim=-62, size=(1400, 760))


def write_table(p: Params, parts, rows, path: Path):
    """Generated parts list (Turkish) for the team; regenerated with the STLs so it can't drift."""
    rv = {r["id"]: r for r in rows}
    L = ["# Parça listesi (otomatik üretildi: `python hardware/parts/parts.py`)", "",
         "**Hiçbiri basılıp denenmedi.** `olcum-bekliyor`: gerçek ölçü alınmadan seri basılmaz (yer tutucu ölçüyle "
         "basılan tek bir deneme parçası ölçüyü doğrulamak için kullanılabilir). `numune-basilabilir`: geometri açık bir "
         "ölçüme bağlı değil, önce **bir adet** basılıp kabul ölçütüne bakılır. Gram: %100 dolu PLA üst sınırı "
         f"(yoğunluk {PLA_DENSITY} g/cm³); 3 duvar + %20 dolguyla gerçek tüketim küçük parçalarda bunun ~%60–80'i.", "",
         "| # | Dosya (`stl/`) | Görev | Adet | Malzeme | Durum | Ölçümler | g/adet | Kurulu ölçü (mm) |",
         "|---|---|---|---|---|---|---|---|---|"]
    total = 0.0
    for i, q in enumerate(parts, 1):
        r = rv[q.id]
        total += r["grams_solid"] * q.qty
        L.append(f"| {i} | `{q.id}.stl` (r1) | {q.title} | {q.qty} | {q.material} | {q.status} | {', '.join(q.needs) or '-'} | "
                 f"{r['grams_solid']:.1f} | {' × '.join(f'{v:g}' for v in r['size'])} |")
    L += ["", f"**Toplam (tüm adetler, dolu üst sınır):** {total:.0f} g PLA.", "", "## Parça ayrıntıları", ""]
    for i, q in enumerate(parts, 1):
        L.append(f"### {i}. `{q.id}`: {q.title}")
        L.append("")
        for k, v in (("Oturduğu yer", q.seat), ("Bağlantı malzemesi", q.hardware), ("Baskı", q.print_notes),
                     ("Fiziksel kabul", q.accept)):
            if v:
                L.append(f"- **{k}:** {v}")
        if q.holes:
            L.append("- **Montaj delikleri (kurulu koordinat, mm):** " + "; ".join(
                f"({h['x']:g}, {h['y']:g}) Ø{h['d']:g} {h['screw']}" for h in q.holes))
        L.append("")
    L += ["## Gerekli fiziksel ölçümler", "", "| No | Ne ölçülecek | Araç | Şu anki değer | Tür | Etkilediği parçalar |",
          "|---|---|---|---|---|---|"]
    for k, m in MEASUREMENTS.items():
        L.append(f"| {k} | {m['what']} | {m['tool']} | {m['default']} | {m['kind']} | {', '.join(m['used_by'])} |")
    L += ["", "## Işık kabini kesim listesi (hazır levha, kalınlık M18)", "", "| Levha | Adet | Ölçü (mm) |", "|---|---|---|"]
    for c in cabinet_cut_list(p):
        L.append(f"| {c['name']} | {c['qty']} | {c['size'][0]:g} × {c['size'][1]:g} |")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--preview", action="store_true", help="also write the overview pictures")
    args = ap.parse_args()
    p = Params()
    parts = build_all(p)
    check_all(p, parts)
    rows = describe(p, parts)
    stl = args.out / "stl"
    stl.mkdir(parents=True, exist_ok=True)
    total = 0.0
    for q, r in zip(parts, rows):
        to_trimesh(q.print_solid()).export(stl / f"{q.id}.stl")
        total += r["grams_solid"] * r["qty"]
        print(f"{q.id:24s} x{q.qty}  {r['size']} mm  {r['vol']:6.1f} cm3  {q.status}")
    print(f"{len(parts)} parts, checks passed; solid PLA upper bound for all quantities: {total:.0f} g")
    with open(args.out / "interfaces.json", "w", encoding="utf-8") as f:
        json.dump(interfaces(p, parts, rows), f, ensure_ascii=False, indent=1)
    write_table(p, parts, rows, args.out / "PARCALAR.md")
    if args.preview:
        render_overview(parts, args.out / "overview.png")
        render_holder_kit(p, parts, args.out / "holder_kit.png")
        render_wet_kit(p, parts, args.out / "wet_kit.png")
        print("pictures -> overview.png, holder_kit.png, wet_kit.png")


INTERFACES_PATH = HERE / "interfaces.json"


def load_interfaces():
    """For other scripts (assembly): the committed interface file, without rebuilding anything."""
    return json.loads(INTERFACES_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
