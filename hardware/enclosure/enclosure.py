"""Parametric electronics enclosure for AquaSentinel, v2 -> STL.

Holds everything in the final (soldered) build of BOM v3 and wiring v2:

  * Arduino UNO Q on 8 mm standoffs (standard UNO hole pattern); its USB-C
    lines up with a cut-out in the left wall (camera OTG adapter / service)
  * three MOSFET modules (LR7843 or D4184) (valve, pump, spare) in railed bays
  * the 4 x 6 cm signal perfboard (buzzer, BC337, resistors, DS18B20 pull-up)
  * the 5 x 5 cm power perfboard (fuse holder, terminal blocks, 1000 uF, star
    ground)
  * the KCD4 main switch in the front wall (cuts only pump + valve, wiring v2)
  * the 12 V barrel jack in a cradle behind a hole in the back wall, held with
    a zip tie (strain relief)
  * three cable notches in the left wall (pump, valve, temperature probe),
    closed from above by tongues on the lid, each with a zip-tie anchor inside:
    cables are lifted out without unscrewing anything when the lid is off
  * floor vents under the UNO Q + high wall vents under the lid skirt (the box
    stands on 12 mm feet, so air flows up through it); drips from above hit the
    lid and its skirt
  * four ears with M3 holes to bolt the box (on printed spacers) to the base
    plate of the device, outside the spill tray
  * lid: 0.6 mm window over the LED matrix (print in clear PETG), 16 mm reset
    button, board power-button access, buzzer holes, debossed labels
  * brand plate for the front wall (raised "AquaSentinel" lettering, two-colour
    print by filament change)

Every size marked MEASURE in Params comes from a product listing or a guess,
not from a part in hand: the build prints them as "to measure" and they must be
checked against the real part before printing (see README).

    pip install manifold3d trimesh matplotlib
    python hardware/enclosure/enclosure.py --preview

Coordinates: origin at the inside corner of the base (front-left, on the
floor), x along the length, y towards the back, z up. All dimensions in mm.
UNO Q positions come from Arduino's mechanical drawing
(docs-content/.../uno-q/datasheet/assets/mechanical_drawing_unoq.svg).
"""

import argparse
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, FillRule, Manifold

OUT = Path(__file__).resolve().parent
SEGMENTS = 48
EPS = 0.01
PETG_G_PER_CM3 = 1.27
PRINTER_BED = (220.0, 220.0, 250.0)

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
    inner_x: float = 200.0
    inner_y: float = 112.0
    inner_h: float = 42.0  # floor to the underside of the lid

    # UNO Q placement (board origin, in inner coordinates)
    board_x: float = 1.0  # close to the left wall so the USB-C reaches the cut-out
    board_y: float = 8.0
    standoff_h: float = 8.0  # clears the ~5 mm connectors under the board
    standoff_d: float = 6.5
    screw_hole_d: float = 2.6  # M3 self-tapping into PETG
    pcb_t: float = 1.6
    usb_cut_w: float = 14.0  # room for the OTG adapter's overmould
    usb_cut_h: float = 8.0

    # Railed bays (x0, y0, x1, y1). Parts are held with double-sided foam tape.
    # MEASURE: MOSFET module outline (LR7843 listed as 33 x 16 mm; the bay allows up to 42 x 21)
    mosfet_bays: tuple = ((76.0, 52.0, 118.0, 73.0),   # #1 valve (D5)
                          (76.0, 77.0, 118.0, 98.0),   # #2 pump (D6)
                          (14.0, 68.0, 56.0, 89.0))    # #3 spare, already wired-ready
    signal_board: tuple = (78.0, 6.0, 138.0, 46.0)     # 4 x 6 cm perfboard, long side along x
    power_board: tuple = (142.0, 52.0, 192.0, 102.0)   # 5 x 5 cm perfboard
    rail_h: float = 3.0
    rail_w: float = 1.6
    rail_clear: float = 0.5  # gap between a rail and the part outline

    # Corner pillars for the lid screws
    pillar_r: float = 4.5
    pillar_inset: float = 2.5

    # Main switch (KCD4 rocker) in the front wall. MEASURE: cut-out from the switch's own body.
    switch_x: float = 165.0
    switch_z: float = 17.8
    # w x h. Common KCD4 cut-out is 30 x 22 (not on the product page); mounted with the rocker vertical so the
    # top edge of the hole is a 22 mm bridge, not 30 mm (audit: sag risk)
    switch_cut: tuple = (22.0, 30.0)
    switch_depth: float = 28.0  # body behind the panel (keep-out)

    # 12 V barrel jack (cable-type female jack with screw terminals) in a cradle at the back wall.
    jack_x: float = 130.0
    jack_body_d: float = 11.0  # MEASURE: body diameter of the jack
    jack_len: float = 34.0  # MEASURE: jack + terminal block length (keep-out)
    jack_hole_d: float = 8.0  # plug barrel goes through the wall into the jack
    cradle_h: float = 4.0  # floor of the cradle under the jack body

    # Cable notches in the left wall: (y centre, width), cable sits on the notch bottom
    notches: tuple = ((70.0, 7.0), (82.0, 7.0), (94.0, 7.0))  # pump, valve, temperature probe
    notch_bottom: float = 22.0
    notch_cable_gap: float = 6.0  # opening height left under the lid tongue (cable <= 6 mm)
    tongue_clear: float = 0.3
    anchor_x: float = 6.5  # zip-tie anchors on the floor, inside each notch

    # Vents
    vent_w: float = 2.2
    vent_h: float = 5.0
    vent_pitch: float = 6.0
    vent_top_gap: float = 3.0  # below the top of the wall
    floor_vents: tuple = (22.0, 20.0, 62.0, 48.0)  # slot field under the UNO Q (x0, y0, x1, y1)

    # Mounting ears on the front and back walls, for M3 bolts through the base plate
    ear_x: tuple = (20.0, 180.0)
    ear_len: float = 9.0
    ear_w: float = 14.0
    ear_t: float = 4.0
    ear_hole_d: float = 3.4
    foot_h: float = 12.0  # printed spacers under the ears
    foot_d: float = 10.0

    # Lid
    lid_t: float = 2.4
    skirt_gap: float = 1.2  # air gap between skirt and wall
    skirt_t: float = 1.6
    skirt_h: float = 10.0
    lid_hole_d: float = 3.4
    window_t: float = 0.6  # plastic left over the LED matrix
    window_margin: float = 2.0
    reset_button_d: float = 16.2
    reset_button_xy: tuple = (66.0, 100.0)
    reset_button_depth: float = 25.0  # MEASURE: body + nut below the lid (keep-out)
    power_access_d: float = 5.0
    buzzer_xy: tuple = (108.0, 26.0)  # buzzer position on the signal perfboard
    buzzer_hole_d: float = 2.0
    label_depth: float = 0.6
    label_h: float = 5.0  # debossed lid labels: >= 5 mm bold so the walls between strokes print (audit)
    label_spacing: float = 1.0

    # Brand plate on the front wall
    plate_size: tuple = (128.0, 24.0, 3.0)
    plate_x: float = 76.0  # centre, inner x
    plate_z: float = 15.0  # centre (clear of the ears below and the lid skirt above)
    plate_text_h: float = 1.0  # raised lettering
    plate_hole_dx: float = 58.0  # holes at +-dx from the centre
    measure: tuple = field(default=(
        "MOSFET module outline (bay 42 x 21 mm max)",
        "KCD4 panel cut-out (30 x 22 mm assumed, fitted vertically) and body depth (28 mm)",
        "barrel jack body diameter (11 mm) and length with terminals (34 mm)",
        "16 mm reset button: depth below the panel incl. nut (25 mm)",
        "cable diameters: pump, valve, DS18B20 (<= 6 mm)",
        "UNO Q USB-C and LED matrix positions (paper print of the plan view)",
    ))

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

    @property
    def switch_keepout(self):
        w = self.switch_cut[0]
        return (self.switch_x - w / 2 - 2, 0.0, self.switch_x + w / 2 + 2, self.switch_depth)

    @property
    def jack_z(self):
        return self.cradle_h + self.jack_body_d / 2

    @property
    def jack_keepout(self):
        r = self.jack_body_d / 2 + 2.5
        return (self.jack_x - r, self.inner_y - self.jack_len, self.jack_x + r, self.inner_y)

    @property
    def reset_keepout(self):
        x, y = self.reset_button_xy
        r = self.reset_button_d / 2 + 3
        return (x - r, y - r, x + r, y + r)

    @property
    def ears(self):
        """(x, y) of each ear hole, outside the front and back walls."""
        off = self.wall + self.ear_len / 2 + 1.0
        return [(x, y) for x in self.ear_x for y in (-off, self.inner_y + off)]

    def board_point(self, bx, by):
        return self.board_x + bx, self.board_y + by

    def footprints(self):
        """Everything that sits on the floor, as (x0, y0, x1, y1), for overlap checks."""
        rects = {"UNO Q": self.board_rect, "signal perfboard": self.signal_board,
                 "power perfboard": self.power_board, "main switch body": self.switch_keepout,
                 "barrel jack": self.jack_keepout}
        for i, r in enumerate(self.mosfet_bays):
            rects[f"MOSFET bay {i + 1}"] = r
        return rects

    def validate(self):
        problems = []
        rects = self.footprints()
        names = list(rects)
        for i, a in enumerate(names):
            ax0, ay0, ax1, ay1 = rects[a]
            if ax0 < 0 or ay0 < 0 or ax1 > self.inner_x or ay1 > self.inner_y:
                problems.append(f"{a} doesn't fit inside the box")
            for b in names[i + 1:]:
                bx0, by0, bx1, by1 = rects[b]
                if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                    problems.append(f"{a} overlaps {b}")
            for px, py in self.pillars:  # square blocks from the corner to pillar centre + pillar_r
                r = self.pillar_r + 0.5
                qx0, qx1 = (0, px + r) if px < self.inner_x / 2 else (px - r, self.inner_x)
                qy0, qy1 = (0, py + r) if py < self.inner_y / 2 else (py - r, self.inner_y)
                if ax0 < qx1 and qx0 < ax1 and ay0 < qy1 and qy0 < ay1:
                    problems.append(f"{a} hits a lid pillar at ({px:g}, {py:g})")
        # The reset button hangs from the lid: it must clear every part that is taller than
        # (inner_h - reset_button_depth) above the floor. Only the modules (~12 mm) are low enough.
        rx0, ry0, rx1, ry1 = self.reset_keepout
        for a in ("UNO Q", "signal perfboard", "power perfboard", "main switch body", "barrel jack"):
            bx0, by0, bx1, by1 = rects[a]
            if rx0 < bx1 and bx0 < rx1 and ry0 < by1 and by0 < ry1:
                problems.append(f"reset button body hits {a}")
        if self.standoff_h + self.pcb_t + 20 > self.inner_h:
            problems.append("less than 20 mm above the board for jumper wires: raise inner_h")
        _, uz = self.usb_center
        vent_z0 = self.inner_h - self.vent_top_gap - self.vent_h
        if uz + self.usb_cut_h / 2 > vent_z0:
            problems.append("USB cut-out runs into the vent slots")
        if self.switch_z + self.switch_cut[1] / 2 > vent_z0 - 1:
            problems.append("switch cut-out runs into the vent slots")
        if self.switch_z - self.switch_cut[1] / 2 < 2:
            problems.append("switch cut-out too close to the floor")
        if self.notch_bottom + self.notch_cable_gap > self.inner_h - self.skirt_h:
            problems.append("cable opening is hidden behind the lid skirt")
        uy, _ = self.usb_center
        for y, w in self.notches:
            if abs(y - uy) < w / 2 + self.usb_cut_w / 2 + 3:
                problems.append(f"cable notch at y={y:g} too close to the USB-C cut-out")
            for px, py in self.pillars:
                if px < 10 and abs(py - y) < self.pillar_r + w / 2 + 1:
                    problems.append(f"cable notch at y={y:g} cuts a lid pillar")
        lid_w = self.outer_x + 2 * (self.skirt_gap + self.skirt_t)
        lid_d = self.outer_y + 2 * (self.skirt_gap + self.skirt_t)
        if max(lid_w, lid_d) > PRINTER_BED[0]:
            problems.append(f"lid {lid_w:.1f} x {lid_d:.1f} mm doesn't fit the 220 mm bed")
        pw = self.plate_size[0]
        if self.plate_x - pw / 2 < 4 or self.plate_x + pw / 2 > self.switch_keepout[0]:
            problems.append("brand plate overlaps the main switch or the wall end")
        if self.plate_z + self.plate_size[1] / 2 > self.inner_h - self.skirt_h - 0.5:
            problems.append("brand plate is hidden by the lid skirt")
        if problems:
            raise ValueError("; ".join(problems))


# --- primitives ---------------------------------------------------------------------

def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, h, d, seg=SEGMENTS):
    return Manifold.cylinder(h, d / 2, d / 2, circular_segments=seg).translate([x, y, z0])


def cyl_y(x, z, y0, length, d):
    """Cylinder along +y (for holes through the front/back walls)."""
    return Manifold.cylinder(length, d / 2, d / 2, circular_segments=SEGMENTS).rotate([-90, 0, 0]).translate([x, y0, z])


def text_solid(text, height, depth, weight="bold", spacing=0.0):
    """Extruded text, cap height ~ height, centred on the origin, extruded along +z from z = 0.

    spacing adds extra mm between letters (keeps the plastic between debossed letters printable).
    """
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath

    prop = FontProperties(family="DejaVu Sans", weight=weight)
    size = height / 0.73
    solid, x = Manifold(), 0.0
    for ch in text:
        if ch.isspace():
            x += 0.32 * size + spacing
            continue
        tp = TextPath((x, 0), ch, size=size, prop=prop)
        polys = [np.asarray(p, dtype=float) for p in tp.to_polygons(closed_only=True) if len(p) >= 3]
        if polys:
            solid += Manifold.extrude(CrossSection(polys, FillRule.EvenOdd), depth)
        x += TextPath((0, 0), ch + "|", size=size, prop=prop).get_extents().width \
            - TextPath((0, 0), "|", size=size, prop=prop).get_extents().width + spacing
    x0, y0, _, x1, y1, _ = solid.bounding_box()
    return solid.translate([-(x0 + x1) / 2, -(y0 + y1) / 2, 0])


def rails(rect, p: Params) -> Manifold:
    """L-shaped locating rails just outside each corner of a footprint."""
    x0, y0, x1, y1 = rect
    c, arm, rw = p.rail_clear, 8.0, p.rail_w
    x0, y0, x1, y1 = x0 - c, y0 - c, x1 + c, y1 + c
    out = Manifold()
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        x_out = (cx - rw, cx) if sx > 0 else (cx, cx + rw)
        y_out = (cy - rw, cy) if sy > 0 else (cy, cy + rw)
        x_arm = (cx - rw, cx + arm) if sx > 0 else (cx - arm, cx + rw)
        y_arm = (cy - rw, cy + arm) if sy > 0 else (cy - arm, cy + rw)
        out += box(x_arm[0], y_out[0], -EPS, x_arm[1], y_out[1], p.rail_h)
        out += box(x_out[0], y_arm[0], -EPS, x_out[1], y_arm[1], p.rail_h)
    return out


def zip_anchor(x, y, along_y=True) -> Manifold:
    """A floor bridge a 3-4 mm zip tie threads under (tunnel 4.2 x 2.0 mm)."""
    sx, sy = (5.0, 8.0) if along_y else (8.0, 5.0)
    a = box(x - sx / 2, y - sy / 2, -EPS, x + sx / 2, y + sy / 2, 4.0)
    if along_y:
        a -= box(x - sx / 2 - EPS, y - 2.1, -2 * EPS, x + sx / 2 + EPS, y + 2.1, 2.0)
    else:
        a -= box(x - 2.1, y - sy / 2 - EPS, -2 * EPS, x + 2.1, y + sy / 2 + EPS, 2.0)
    return a


# --- parts --------------------------------------------------------------------------

def build_base(p: Params) -> Manifold:
    p.validate()
    w = p.wall
    shell = box(-w, -w, -p.floor, p.inner_x + w, p.inner_y + w, p.wall_top)
    shell -= box(0, 0, 0, p.inner_x, p.inner_y, p.wall_top + EPS)

    for bx, by in BOARD_HOLES:
        x, y = p.board_point(bx, by)
        shell += cyl(x, y, -EPS, p.standoff_h + EPS, p.standoff_d)
    for x, y in p.pillars:  # square corner blocks: no thin sliver where a round pillar meets the wall (audit)
        x0, x1 = (-EPS, x + p.pillar_r) if x < p.inner_x / 2 else (x - p.pillar_r, p.inner_x + EPS)
        y0, y1 = (-EPS, y + p.pillar_r) if y < p.inner_y / 2 else (y - p.pillar_r, p.inner_y + EPS)
        shell += box(x0, y0, -EPS, x1, y1, p.wall_top)
    for r in (*p.mosfet_bays, p.signal_board, p.power_board):
        shell += rails(r, p)
    # Barrel-jack cradle: two saddles with a zip-tie slot between them
    r = p.jack_body_d / 2
    for y0 in (p.inner_y - 12.0, p.inner_y - 26.0):
        s = box(p.jack_x - r - 2.5, y0, -EPS, p.jack_x + r + 2.5, y0 + 6.0, p.jack_z)
        s -= Manifold.cylinder(6.0 + 2 * EPS, r + 0.2, r + 0.2, circular_segments=SEGMENTS) \
            .rotate([-90, 0, 0]).translate([p.jack_x, y0 - EPS, p.jack_z])
        shell += s
    shell += zip_anchor(p.jack_x, p.inner_y - 19.0, along_y=False)
    for y, _ in p.notches:
        shell += zip_anchor(p.anchor_x, y, along_y=False)
    # Mounting ears, flush with the bottom of the floor
    for x, y in p.ears:
        y0, y1 = (y - p.ear_len / 2 - 1.0, -w + EPS) if y < 0 else (p.inner_y + w - EPS, y + p.ear_len / 2 + 1.0)
        shell += box(x - p.ear_w / 2, y0, -p.floor, x + p.ear_w / 2, y1, -p.floor + p.ear_t)

    cuts = []
    for bx, by in BOARD_HOLES:
        x, y = p.board_point(bx, by)
        cuts.append(cyl(x, y, 0.8, p.standoff_h + 1, p.screw_hole_d))  # blind hole, floor stays closed
    for x, y in p.pillars:
        cuts.append(cyl(x, y, p.wall_top - 12, 12 + EPS, p.screw_hole_d))
    for x, y in p.ears:
        cuts.append(cyl(x, y, -p.floor - EPS, p.ear_t + 2 * EPS, p.ear_hole_d))
    uy, uz = p.usb_center
    cuts.append(box(-w - EPS, uy - p.usb_cut_w / 2, uz - p.usb_cut_h / 2, EPS, uy + p.usb_cut_w / 2,
                    uz + p.usb_cut_h / 2))
    for y, nw in p.notches:
        cuts.append(box(-w - EPS, y - nw / 2, p.notch_bottom, EPS, y + nw / 2, p.wall_top + EPS))
    sw, sh = p.switch_cut
    cuts.append(box(p.switch_x - sw / 2, -w - EPS, p.switch_z - sh / 2, p.switch_x + sw / 2, EPS,
                    p.switch_z + sh / 2))
    cuts.append(cyl_y(p.jack_x, p.jack_z, p.inner_y - EPS, w + 2 * EPS, p.jack_hole_d))
    for i, sx in enumerate((-1, 1)):
        x = p.plate_x + sx * p.plate_hole_dx
        cuts.append(cyl_y(x, p.plate_z, -w - EPS, w + 2 * EPS, p.lid_hole_d))
    z1 = p.wall_top - p.vent_top_gap
    z0 = z1 - p.vent_h
    sk0, _, sk1, _ = p.switch_keepout
    for y_wall in (-w - EPS, p.inner_y - EPS):
        x = 18.0
        while x + p.vent_w < p.inner_x - 18:
            if not (y_wall < 0 and sk0 - 2 < x + p.vent_w and x < sk1 + 2):
                cuts.append(box(x, y_wall, z0, x + p.vent_w, y_wall + w + 2 * EPS, z1))
            x += p.vent_pitch
    fx0, fy0, fx1, fy1 = p.floor_vents
    x = fx0
    while x + p.vent_w <= fx1:
        cuts.append(box(x, fy0, -p.floor - EPS, x + p.vent_w, fy1, EPS))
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
    # Tongues that drop into the cable notches and hold each cable down
    c = p.tongue_clear
    for y, nw in p.notches:
        lid += box(-w + c, y - nw / 2 + c, p.notch_bottom + p.notch_cable_gap, -c, y + nw / 2 - c,
                   p.wall_top + EPS)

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
    # Debossed labels on the top face
    d = p.label_depth
    for text, (tx, ty) in (("RESET", (rx, ry - 15.0)), ("POWER", (px + 24.0, py + 8.0)), ("ALARM", (bx, by - 12.5))):
        cuts.append(text_solid(text, p.label_h, d + EPS, spacing=p.label_spacing).translate([tx, ty, top - d]))
    for cut in cuts:
        lid -= cut
    return lid


def build_brand_plate(p: Params) -> Manifold:
    """Brand plate, lying flat with its back on the bed (as printed). Raised lettering on top."""
    pw, ph, pt = p.plate_size
    plate = Manifold.cube([pw, ph, pt]).translate([-pw / 2, -ph / 2, 0])
    rim = Manifold.cube([pw, ph, p.plate_text_h]).translate([-pw / 2, -ph / 2, pt])
    rim -= Manifold.cube([pw - 3, ph - 3, p.plate_text_h + 2 * EPS]).translate([-(pw - 3) / 2, -(ph - 3) / 2, pt - EPS])
    plate += rim
    plate += text_solid("AquaSentinel", 8.0, p.plate_text_h + EPS).translate([0, 3.5, pt - EPS])
    # >= 4.5 mm bold: thinner strokes don't print with a 0.4 mm nozzle (audit)
    plate += text_solid("DAPHNIA ERKEN UYARI", 4.5, p.plate_text_h + EPS, spacing=0.4).translate([0, -6.5, pt - EPS])
    for sx in (-1, 1):
        x = sx * p.plate_hole_dx
        plate -= cyl(x, 0, -EPS, pt + p.plate_text_h + 2 * EPS, p.lid_hole_d)
        plate -= cyl(x, 0, pt - 1.6, 1.6 + p.plate_text_h + EPS, 6.0)  # screw head counterbore
    return plate


def build_foot(p: Params) -> Manifold:
    """Spacer under each ear: lifts the box off the base plate (air under the floor vents)."""
    return cyl(0, 0, 0, p.foot_h, p.foot_d) - cyl(0, 0, -EPS, p.foot_h + 2 * EPS, p.ear_hole_d)


def lid_for_printing(lid: Manifold) -> Manifold:
    """Flip the lid so its top face lies on the print bed."""
    flipped = lid.rotate([180, 0, 0])
    lo = flipped.bounding_box()[2]
    return flipped.translate([0, 0, -lo])


def base_for_printing(base: Manifold, p: Params) -> Manifold:
    return base.translate([0, 0, p.floor])


def plate_on_wall(plate: Manifold, p: Params) -> Manifold:
    """Brand plate in its assembled place: back against the front wall."""
    return plate.rotate([90, 0, 0]).translate([p.plate_x, -p.wall, p.plate_z])


# --- checks -------------------------------------------------------------------------

def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def solid_at(m: Manifold, pt) -> bool:
    return (m ^ Manifold.cube([0.05, 0.05, 0.05], center=True).translate(list(pt))).volume() > 0


def check(p: Params, base: Manifold, lid: Manifold, plate: Manifold, foot: Manifold):
    for name, part in (("base", base), ("lid", lid), ("brand plate", plate), ("foot", foot)):
        t = to_trimesh(part)
        assert t.is_watertight and t.is_volume, f"{name} is not a closed solid"
        assert len(part.decompose()) == 1, f"{name} is not one connected piece"
    assert (base ^ lid).volume() < 1e-6, "lid collides with the base"
    wall_plate = plate_on_wall(plate, p)
    assert (base ^ wall_plate).volume() < 1e-6, "brand plate collides with the base"
    assert (lid ^ wall_plate).volume() < 1e-6, "brand plate collides with the lid skirt"
    for name, part in (("base", base_for_printing(base, p)), ("lid", lid_for_printing(lid))):
        lo, hi = np.array(part.bounding_box()[:3]), np.array(part.bounding_box()[3:])
        size = hi - lo
        assert size[0] <= PRINTER_BED[0] and size[1] <= PRINTER_BED[1] and size[2] <= PRINTER_BED[2], \
            f"{name} ({size.round(1)}) doesn't fit the printer"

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
        ("main switch cut-out", base, (p.switch_x, -p.wall / 2, p.switch_z)),
        ("barrel jack hole", base, (p.jack_x, p.inner_y + p.wall / 2, p.jack_z)),
        ("barrel jack seat", base, (p.jack_x, p.inner_y - 9.0, p.jack_z)),
        ("floor vent", base, (p.floor_vents[0] + p.vent_w / 2, (p.floor_vents[1] + p.floor_vents[3]) / 2, -p.floor / 2)),
        *[(f"cable opening y={y:g}", base, (-p.wall / 2, y, p.notch_bottom + 1)) for y, _ in p.notches],
        *[(f"cable opening y={y:g} (lid)", lid, (-p.wall / 2, y, p.notch_bottom + 1)) for y, _ in p.notches],
        *[(f"ear hole {i}", base, (x, y, -p.floor + p.ear_t / 2)) for i, (x, y) in enumerate(p.ears)],
        *[(f"standoff hole {h}", base, (*p.board_point(*h), p.standoff_h - 1)) for h in BOARD_HOLES],
        *[(f"zip-tie tunnel y={y:g}", base, (p.anchor_x, y, 1.0)) for y, _ in p.notches],
    ]
    first = p.board_point(*BOARD_HOLES[0])
    solid_points = [
        ("standoff wall", base, (first[0] + p.standoff_d / 2 - 0.4, first[1], p.standoff_h / 2)),
        ("floor under a standoff", base, (*first, -p.floor / 2)),
        ("lid screw pillar", base, (p.pillars[0][0] + p.pillar_r - 0.5, p.pillars[0][1], p.inner_h / 2)),
        ("thin LED window", lid, (*window, p.wall_top + p.lid_t - p.window_t / 2)),
        ("lid skirt", lid, (-p.wall - p.skirt_gap - p.skirt_t / 2, p.inner_y / 2, p.wall_top - 4)),
        *[(f"lid tongue y={y:g}", lid, (-p.wall / 2, y, p.wall_top - 2)) for y, _ in p.notches],
        ("jack cradle", base, (p.jack_x + p.jack_body_d / 2 + 1.5, p.inner_y - 9.0, 1.0)),
        ("zip-tie bridge", base, (p.anchor_x, p.notches[0][0], 3.0)),
        ("ear", base, (p.ears[0][0] + p.ear_w / 2 - 1.5, p.ears[0][1], -p.floor + 1)),
    ]
    for name, part, pt in open_points:
        assert not solid_at(part, pt), f"{name} should be open at {pt}"
    for name, part, pt in solid_points:
        assert solid_at(part, pt), f"{name} should be solid at {pt}"


def thinnest_features(p: Params):
    """The thin features a printer has to get right (for the production table)."""
    return {"LED window": p.window_t, "lid skirt": p.skirt_t, "rails": p.rail_w,
            "walls/floor/lid": min(p.wall, p.floor, p.lid_t),
            "lid tongue": p.wall - 2 * p.tongue_clear, "label depth": p.label_depth}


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
                                           linewidth=0.6))
            ax.autoscale_view()

    def rect(ax, r, label, colour, alpha=0.25):
        x0, y0, x1, y1 = r
        ax.add_patch(patches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=True, alpha=alpha, color=colour))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, ha="center", va="center", fontsize=8)

    fig = plt.figure(figsize=(14, 11))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.3, 1])

    ax = fig.add_subplot(grid[0, :])
    fill(ax, base.slice(2.0).to_polygons())
    rect(ax, p.board_rect, "Arduino UNO Q", "#1f78b4")
    rect(ax, p.signal_board, "signal perfboard 4×6\n(buzzer, BC337, R)", "#33a02c")
    rect(ax, p.power_board, "power perfboard 5×5\n(fuse, terminals,\n1000 µF, star GND)", "#e31a1c")
    for i, (r, n) in enumerate(zip(p.mosfet_bays, ("valve D5", "pump D6", "spare"))):
        rect(ax, r, f"MOSFET {i + 1}\n{n}", "#ff7f00")
    rect(ax, p.switch_keepout, "KCD4 main\nswitch body", "#6a3d9a", 0.15)
    rect(ax, p.jack_keepout, "12 V\njack", "#999999", 0.3)
    x0, y0, x1, y1 = p.reset_keepout
    ax.add_patch(patches.Circle(p.reset_button_xy, (x1 - x0) / 2, fill=False, ls="--", color="#6a3d9a"))
    ax.text(*p.reset_button_xy, "reset\n(on lid)", ha="center", va="center", fontsize=7)
    ax.annotate("USB-C", xy=(-p.wall, p.usb_center[0]), xytext=(-34, p.usb_center[0]),
                arrowprops={"arrowstyle": "->"}, va="center", fontsize=8)
    for (y, _), n in zip(p.notches, ("pump", "valve", "temp")):
        ax.annotate(n, xy=(-p.wall, y), xytext=(-34, y), arrowprops={"arrowstyle": "->"}, va="center", fontsize=8)
    ax.set_title(f"Base v2, plan section 2 mm above the floor (inside {p.inner_x:g} × {p.inner_y:g} × {p.inner_h:g} mm)",
                 fontsize=11)
    ax.set_aspect("equal")
    ax.set_xlim(-40, p.inner_x + 10)

    ax = fig.add_subplot(grid[1, 0])
    fill(ax, lid.slice(p.wall_top + p.lid_t - 0.3).to_polygons(), "0.7")
    ax.set_title("Lid from above (section 0.3 mm under its top: labels show)", fontsize=10)
    ax.set_aspect("equal")

    ax = fig.add_subplot(grid[1, 1])
    fill(ax, base.rotate([-90, 0, 0]).slice(p.wall / 2).to_polygons())
    fill(ax, plate_on_wall(build_brand_plate(p), p).rotate([-90, 0, 0]).slice(p.wall + 1.5).to_polygons(), "#7fb3d5")
    ax.set_title("Front wall (section through it) and brand plate: switch cut-out, plate screws", fontsize=10)
    ax.set_aspect("equal")

    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def build_all(p: Params | None = None):
    p = p or Params()
    base, lid, plate, foot = build_base(p), build_lid(p), build_brand_plate(p), build_foot(p)
    return p, base, lid, plate, foot


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT / "stl")
    ap.add_argument("--preview", action="store_true", help="also write preview.png (needs matplotlib)")
    args = ap.parse_args()

    p, base, lid, plate, foot = build_all()
    check(p, base, lid, plate, foot)
    args.out.mkdir(parents=True, exist_ok=True)
    parts = {"enclosure_base": base_for_printing(base, p), "enclosure_lid": lid_for_printing(lid),
             "enclosure_brand_plate": plate, "enclosure_foot": foot}
    for name, m in parts.items():
        to_trimesh(m).export(args.out / f"{name}.stl")
    print("enclosure v2: " + ", ".join(f"{n}.stl" for n in parts) + " (checks passed)")
    print(f"  outside {p.outer_x:.1f} x {p.outer_y:.1f} mm, base height {p.inner_h + p.floor:.1f} mm, "
          f"lid {p.outer_x + 2 * (p.skirt_gap + p.skirt_t):.1f} x {p.outer_y + 2 * (p.skirt_gap + p.skirt_t):.1f} mm")
    total = base.volume() + lid.volume() + plate.volume() + 4 * foot.volume()
    print(f"  solid plastic ~ {total / 1000:.0f} cm3 (~{total / 1000 * PETG_G_PER_CM3:.0f} g PETG if printed solid; "
          "see README for the sliced estimate)")
    print("  to measure before printing: " + "; ".join(p.measure))
    if args.preview:
        preview(p, base, lid, OUT / "preview.png")
        print("  preview -> preview.png")


if __name__ == "__main__":
    main()
