"""Generate the AquaSentinel wiring schematic for KiCad (aquasentinel.kicad_sch).

    python hardware/wiring/kicad/generate.py            # schematic, symbol library, project
    python hardware/wiring/kicad/generate.py --export   # + KiCad ERC, PDF, SVG, PNG (needs KiCad)

The design is the NETS table below, which matches the connection table in
hardware/wiring/README.md. Every part pin gets a short wire to a net label or a power
symbol (a few short connections are drawn as wires), so the drawing can only connect what
NETS says. `nets_from_drawing()` reads the connections back from the drawn geometry; the
tests compare the two. `--export` runs KiCad's own electrical rules check (ERC) and stops
on any error or warning; CI runs the same check in KiCad's Docker image.

File format: KiCad 8 (opens in KiCad 8, 9 and 10). Coordinates are in mm.
"""

import os
import shutil
import subprocess
import sys
import uuid
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "aquasentinel.kicad_sch"
PROJECT = "aquasentinel"
NS = uuid.UUID("6f1c2d8e-3b1a-4d2e-9a77-a9a5e2c1d0f1")  # fixed, so the file is the same every run
ROOT_UUID = str(uuid.uuid5(NS, "root"))
G = 2.54
POWER_NETS = ("+12V", "+12V_SW", "+5V", "+3V3", "GND")

# net -> pins ("REF.PIN" by pin name). Mirrors hardware/wiring/README.md.
NETS = {
    "+12V_IN": ["J1.+", "F1.1"],                       # jack to fuse
    "+12V": ["F1.2", "A1.VIN", "SW2.1"],                # after the fuse: board (always on) and main switch
    "+12V_SW": ["SW2.2", "U1.DC+", "U2.DC+", "C1.+"],   # after the main switch: pump and valve only
    "GND": ["J1.-", "A1.GND", "U1.DC-", "U2.DC-", "U1.GND", "U2.GND", "R1.2", "R2.2", "Q1.E", "SW1.2", "U3.GND",
            "C1.-", "R5.2"],
    "+5V": ["A1.5V", "BZ1.+"],
    "+3V3": ["A1.3V3", "U3.VDD", "R4.1"],
    "TEMP": ["A1.D2", "U3.DQ", "R4.2"],
    "BTN": ["A1.D4", "SW1.1"],
    "VALVE": ["A1.D5", "U1.SIG", "R1.1"],
    "PUMP": ["A1.D6", "U2.SIG", "R2.1"],
    "BUZZ": ["A1.D7", "R3.1"],
    "BUZZ_BASE": ["R3.2", "Q1.B", "R5.1"],
    "BUZZ_LOW": ["BZ1.-", "Q1.C"],
    "VALVE_COIL+": ["U1.OUT+", "K1.1", "D1.K", "C2.1"],
    "VALVE_COIL-": ["U1.OUT-", "K1.2", "D1.A", "C2.2"],
    "PUMP_MOTOR+": ["U2.OUT+", "M1.+", "D2.K", "C3.1"],
    "PUMP_MOTOR-": ["U2.OUT-", "M1.-", "D2.A", "C3.2"],
}


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(str(p) for p in parts)))


def num(v):
    v = round(v, 4)
    return str(int(v)) if v == int(v) else f"{v:g}"


def font(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})){extra})"


# --- symbol library (drawn inline in the schematic) -------------------------

@dataclass
class Pin:
    number: str
    name: str
    kind: str  # input, output, bidirectional, passive, power_in, power_out
    x: float   # library coordinates: y points up
    y: float
    angle: int  # 0: body to the right of the pin end, 180: left, 90: above, 270: below
    length: float = G


@dataclass
class SymbolDef:
    name: str
    ref: str
    graphics: list
    pins: list
    show_pin_names: bool = True
    show_pin_numbers: bool = False
    power: bool = False
    value: str = ""
    fields: str = "above"  # where the reference and value go: above, above_right, left, right (two-pin parts)
    half_w: float = 0      # box size, for placing the reference and value
    half_h: float = 0

    @property
    def lib_id(self):
        return f"{PROJECT}:{self.name}"  # all parts, power symbols included, are in aquasentinel.kicad_sym

    def sexpr(self, in_library=False):
        """The symbol as embedded in the schematic, or (in_library) as in the .kicad_sym file."""
        pin_names = "(pin_names (offset 0.508))" if self.show_pin_names else "(pin_names (offset 0) hide)"
        numbers = "" if self.show_pin_numbers else "(pin_numbers hide)"
        hidden = font(1.27, " hide")
        props = (f'(property "Reference" "{self.ref}" (at 0 0 0) {font()})'
                 f'(property "Value" "{self.value or self.name}" (at 0 0 0) {font()})'
                 f'(property "Footprint" "" (at 0 0 0) {hidden})'
                 f'(property "Datasheet" "" (at 0 0 0) {hidden})')
        pins = []
        for p in self.pins:
            hide = " hide" if self.power else ""
            pins.append(f"(pin {p.kind} line (at {num(p.x)} {num(p.y)} {p.angle}) (length {num(p.length)}){hide} "
                        f'(name "{p.name}" {font()}) (number "{p.number}" {font()}))')
        flag = "(power) " if self.power else ""
        return (f'(symbol "{self.name if in_library else self.lib_id}" {flag}{numbers} {pin_names} (exclude_from_sim no) (in_bom {"no" if self.power else "yes"}) '
                f'(on_board yes) {props} (symbol "{self.name}_0_1" {" ".join(self.graphics)}) '
                f'(symbol "{self.name}_1_1" {" ".join(pins)}))')


def rect(x1, y1, x2, y2, fill="background"):
    return f"(rectangle (start {num(x1)} {num(y1)}) (end {num(x2)} {num(y2)}) (stroke (width 0.254) (type default)) (fill (type {fill})))"


def line(*points, width=0.254, fill="none"):
    pts = " ".join(f"(xy {num(x)} {num(y)})" for x, y in points)
    return f"(polyline (pts {pts}) (stroke (width {width}) (type default)) (fill (type {fill})))"


def circle(x, y, r, fill="none"):
    return f"(circle (center {num(x)} {num(y)}) (radius {num(r)}) (stroke (width 0.254) (type default)) (fill (type {fill})))"


def text(t, x, y, size=1.27):
    return f'(text "{t}" (at {num(x)} {num(y)} 0) {font(size)})'


def box(name, ref, half_w, half_h, left, right, label="", top=(), bottom=(), fields="left"):
    """A box with named pins: left/right = [(number, name, kind, y)], top/bottom = [(number, name, kind, x)].
    Supplies go on top and ground at the bottom, so power symbols stand upright."""
    pins = [Pin(n, nm, k, -half_w - G, y, 0) for n, nm, k, y in left]
    pins += [Pin(n, nm, k, half_w + G, y, 180) for n, nm, k, y in right]
    pins += [Pin(n, nm, k, x, half_h + G, 270) for n, nm, k, x in top]
    pins += [Pin(n, nm, k, x, -half_h - G, 90) for n, nm, k, x in bottom]
    graphics = [rect(-half_w, half_h, half_w, -half_h)]
    if label:
        graphics.append(text(label, 0, 0, 1.0))
    return SymbolDef(name, ref, graphics, pins, fields=fields, half_w=half_w, half_h=half_h)


SYMBOLS = {
    "UNO_Q": box("UNO_Q", "A", 12.7, 10.16, [],
                 [("5", "D2", "bidirectional", 5.08), ("6", "D4", "input", 2.54), ("7", "D5", "output", 0),
                  ("8", "D6", "output", -2.54), ("9", "D7", "output", -5.08)],
                 "MCU: STM32U585",
                 top=[("1", "VIN", "power_in", -5.08), ("2", "5V", "power_out", 0), ("3", "3V3", "power_out", 5.08)],
                 bottom=[("4", "GND", "power_in", 0)]),
    "D4184": box("D4184", "U", 12.7, 7.62,
                 [("3", "SIG", "input", 0)],
                 [("5", "OUT+", "passive", 2.54), ("6", "OUT-", "passive", -2.54)],
                 top=[("1", "DC+", "power_in", 0)],
                 bottom=[("2", "DC-", "power_in", 0), ("4", "GND", "passive", 5.08)], fields="above_right"),
    "DS18B20_probe": box("DS18B20_probe", "U", 7.62, 5.08, [],
                         [("2", "DQ", "bidirectional", 0)],
                         top=[("1", "VDD", "power_in", 0)], bottom=[("3", "GND", "power_in", 0)]),
    "DC_jack": box("DC_jack", "J", 5.08, 5.08, [], [], "12 V 3 A",
                   top=[("1", "+", "passive", 0)], bottom=[("2", "-", "passive", 0)]),
    "R": SymbolDef("R", "R", [rect(-1.016, 2.54, 1.016, -2.54, "none")],
                   [Pin("1", "1", "passive", 0, 3.81, 270, 1.27), Pin("2", "2", "passive", 0, -3.81, 90, 1.27)],
                   show_pin_names=False, fields="right"),
    "D": SymbolDef("D", "D", [
        line((1.27, 1.27), (1.27, -1.27), (-1.27, 0), (1.27, 1.27)),
        line((-1.27, 1.27), (-1.27, -1.27))],
        [Pin("1", "K", "passive", -3.81, 0, 0), Pin("2", "A", "passive", 3.81, 0, 180)], show_pin_names=False),
    "NPN": SymbolDef("NPN", "Q", [
        circle(1.27, 0, 2.794), line((0.635, 1.905), (0.635, -1.905), width=0.508),
        line((0.635, 0.635), (2.54, 2.54)), line((0.635, -0.635), (2.54, -2.54)),
        line((1.778, -1.778), (2.54, -2.54), (1.524, -2.54), (1.778, -1.778), fill="outline"),
        line((-2.54, 0), (0.635, 0))],
        [Pin("2", "B", "passive", -5.08, 0, 0), Pin("1", "C", "passive", 2.54, 5.08, 270, 2.54),
         Pin("3", "E", "passive", 2.54, -5.08, 90, 2.54)], show_pin_names=False, fields="right"),
    "Buzzer": SymbolDef("Buzzer", "BZ", [rect(-2.54, 2.54, 2.54, -2.54, "none"),
                                         line((-1.27, 1.27), (1.27, 1.27), (1.27, -1.27), (-1.27, -1.27)),
                                         text("+", -1.6, 3.6)],
                        [Pin("1", "+", "passive", 0, 5.08, 270), Pin("2", "-", "passive", 0, -5.08, 90)],
                        show_pin_names=False, fields="right"),
    "Solenoid_valve": SymbolDef("Solenoid_valve", "K", [rect(-2.54, 2.54, 2.54, -2.54, "none"),
                                                        line((-2.54, -2.54), (2.54, 2.54))],
                                [Pin("1", "1", "passive", 0, 5.08, 270), Pin("2", "2", "passive", 0, -5.08, 90)],
                                show_pin_names=False, fields="right"),
    "Motor": SymbolDef("Motor", "M", [circle(0, 0, 2.54), text("M", 0, 0, 1.6)],
                       [Pin("1", "+", "passive", 0, 5.08, 270), Pin("2", "-", "passive", 0, -5.08, 90)],
                       show_pin_names=False, fields="right"),
    "Fuse": SymbolDef("Fuse", "F", [rect(-1.905, 0.762, 1.905, -0.762, "none"), line((-1.905, 0), (1.905, 0))],
                      [Pin("1", "1", "passive", -3.81, 0, 0, 1.905), Pin("2", "2", "passive", 3.81, 0, 180, 1.905)],
                      show_pin_names=False),
    "Switch": SymbolDef("Switch", "SW", [circle(-2.032, 0, 0.508), circle(2.032, 0, 0.508),
                                         line((-1.651, 0.254), (2.032, 1.778))],
                        [Pin("1", "1", "passive", -5.08, 0, 0), Pin("2", "2", "passive", 5.08, 0, 180)],
                        show_pin_names=False),
    "C": SymbolDef("C", "C", [line((-2.032, 0.508), (2.032, 0.508), width=0.508),
                              line((-2.032, -0.508), (2.032, -0.508), width=0.508)],
                   [Pin("1", "1", "passive", 0, 3.81, 270, 3.302), Pin("2", "2", "passive", 0, -3.81, 90, 3.302)],
                   show_pin_names=False, fields="right"),
    "C_pol": SymbolDef("C_pol", "C", [rect(-2.032, 0.889, 2.032, 0.381, "none"),
                                      rect(-2.032, -0.381, 2.032, -0.889, "outline"), text("+", -1.6, 1.8)],
                       [Pin("1", "+", "passive", 0, 3.81, 270, 2.921), Pin("2", "-", "passive", 0, -3.81, 90, 2.921)],
                       show_pin_names=False, fields="right"),
    "Button": SymbolDef("Button", "SW", [circle(-2.032, 0, 0.508), circle(2.032, 0, 0.508),
                                         line((-1.524, 1.27), (2.032, 1.27)), line((0, 1.27), (0, 2.54))],
                        [Pin("1", "1", "passive", -5.08, 0, 0), Pin("2", "2", "passive", 5.08, 0, 180)],
                        show_pin_names=False),
}
for net, shape in {"+12V": "up", "+12V_SW": "up", "+5V": "up", "+3V3": "up", "GND": "down"}.items():
    graphics = ([line((0, 0), (0, 1.27)), line((-0.762, 1.27), (0, 2.54), (0.762, 1.27), (-0.762, 1.27))]
                if shape == "up" else
                [line((0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27))])
    SYMBOLS[net] = SymbolDef(net, "#PWR", graphics, [Pin("1", net, "power_in", 0, 0, 90 if shape == "up" else 270, 0)],
                             show_pin_names=False, power=True, value=net)
SYMBOLS["PWR_FLAG"] = SymbolDef("PWR_FLAG", "#FLG", [line((0, 0), (0, 1.27), (-1.016, 1.905), (0, 2.54), (1.016, 1.905), (0, 1.27))],
                                [Pin("1", "pwr", "power_out", 0, 0, 90, 0)], show_pin_names=False, power=True,
                                value="PWR_FLAG")


# --- placed parts ------------------------------------------------------------

@dataclass
class Part:
    ref: str
    symbol: str
    value: str
    x: float  # schematic coordinates: y points down
    y: float
    footprint_note: str = ""
    stubs: dict = field(default_factory=dict)  # pin name -> stub length override

    @property
    def sym(self):
        return SYMBOLS[self.symbol]

    def pin_point(self, pin):
        return self.x + pin.x, self.y - pin.y

    def pin(self, name):
        for p in self.sym.pins:
            if p.name == name:
                return p
        raise KeyError(f"{self.ref} has no pin {name}")


PARTS = [
    Part("J1", "DC_jack", "12V DC in", 17 * G, 30 * G),
    Part("F1", "Fuse", "3A fuse (5x20)", 14 * G, 20 * G),
    Part("SW2", "Switch", "Main switch (pump+valve)", 26 * G, 20 * G),
    Part("C1", "C_pol", "1000uF 25V", 76 * G, 33 * G),
    Part("A1", "UNO_Q", "Arduino UNO Q", 46 * G, 38 * G),
    Part("U1", "D4184", "D4184 (valve)", 82 * G, 20 * G),
    Part("R1", "R", "10k", 68 * G, 28 * G),
    Part("K1", "Solenoid_valve", "12V NC valve (model TBD)", 100 * G, 16 * G),
    Part("D1", "D", "1N4007", 100 * G, 30 * G),
    Part("C2", "C", "100nF", 116 * G, 20 * G),
    Part("U2", "D4184", "D4184 (pump)", 82 * G, 46 * G),
    Part("R2", "R", "10k", 68 * G, 54 * G),
    Part("M1", "Motor", "12V peristaltic pump", 100 * G, 42 * G),
    Part("D2", "D", "1N4007", 100 * G, 56 * G),
    Part("C3", "C", "100nF", 116 * G, 46 * G),
    Part("U3", "DS18B20_probe", "DS18B20 probe", 12 * G, 48 * G),
    Part("R4", "R", "4.7k", 24 * G, 44 * G),
    Part("SW1", "Button", "Reset button", 24 * G, 62 * G),
    Part("BZ1", "Buzzer", "5V active buzzer", 52 * G, 60 * G),
    Part("Q1", "NPN", "BC337", 51 * G, 68 * G),
    Part("R3", "R", "1k", 46 * G, 64 * G),
    Part("R5", "R", "10k", 46 * G, 71.5 * G),
]
PART = {p.ref: p for p in PARTS}

# Nets that get a PWR_FLAG (driven by the external 12 V supply, not by a part pin).
FLAGS = {"+12V": (7 * G, 24 * G), "+12V_SW": (33 * G, 24 * G), "GND": (7 * G, 36 * G)}
# Short connections drawn as wires instead of labels: net -> (paths through these points, label point).
# Each path starts on a pin or on a corner of an earlier path (a junction) and ends on a pin;
# the label sits on one of the corners.
DIRECT = {
    "BUZZ_LOW": ([[(52 * G, 62 * G), (52 * G, 64 * G), (52 * G, 66 * G)]], (52 * G, 64 * G), 0),
    "BUZZ_BASE": ([[(46 * G, 65.5 * G), (46 * G, 68 * G), (49 * G, 68 * G)], [(46 * G, 68 * G), (46 * G, 70 * G)]],
                  (46 * G, 68 * G), 180),
}
NOTES_AT = (32 * G, 6 * G)

NOTES = [
    "AquaSentinel wiring v2 - matches hardware/wiring/README.md (connection table)",
    "F1 3 A fuse right after the jack. VIN is always on; SW2 (main switch) cuts only +12V_SW (pump, valve)",
    "D5 HIGH = valve open (normally-closed: no power = water off). D6 HIGH = pump on (on/off, no PWM)",
    "10k pull-downs on D5/D6 keep valve and pump off while the MCU boots; R5 keeps the buzzer off",
    "1N4007 and 100 nF across each load: stripe (K) to OUT+. C1 1000 uF at the modules' power input",
    "D4184 terminal names vary: DC+/DC- or VIN+/VIN- (power), OUT+/OUT- (load), PWM/TRIG (signal = SIG)",
    "Buzzer from 5V through the NPN: base current ~2.6 mA with 1k",
    "D4 has the MCU's internal pull-up: pressed = LOW. Avoid D0/D1 (UART)",
    "Star ground: supply -, board GND and both modules' DC- meet at one terminal",
]


def outward(pin):
    """Unit step (schematic coordinates) from the pin end away from the part body."""
    return {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[pin.angle]


def pin_net():
    out = {}
    for net, members in NETS.items():
        for member in members:
            ref, name = member.split(".", 1)
            out[(ref, name)] = net
    return out


@dataclass
class Drawing:
    instances: list = field(default_factory=list)  # (lib_id, ref, value, x, y, rot, pin uuids)
    wires: list = field(default_factory=list)       # ((x1, y1), (x2, y2))
    labels: list = field(default_factory=list)      # (net, x, y, angle)
    power: list = field(default_factory=list)       # (net, x, y, rot, ref, direction it points)
    texts: list = field(default_factory=list)
    junctions: list = field(default_factory=list)   # (x, y) where three wires meet


def build():
    d = Drawing()
    nets = pin_net()
    pwr = 0
    for part in PARTS:
        d.instances.append((part.sym.lib_id, part.ref, part.value, part.x, part.y, 0, [p.number for p in part.sym.pins]))
        for pin in part.sym.pins:
            net = nets.get((part.ref, pin.name))
            if net is None:
                raise ValueError(f"{part.ref}.{pin.name} is not in NETS")
            if net in DIRECT:
                continue
            dx, dy = outward(pin)
            length = part.stubs.get(pin.name, 2 * G)
            x0, y0 = part.pin_point(pin)
            x1, y1 = x0 + dx * length, y0 + dy * length
            if net in POWER_NETS and dx:
                x1, y1 = x0 + dx * G, y0
                d.wires.append(((x0, y0), (x1, y1)))
                x0, y0 = x1, y1
                dx, dy = 0, (-1 if net != "GND" else 1)
                x1, y1 = x0, y0 + dy * G
            d.wires.append(((x0, y0), (x1, y1)))
            if net in POWER_NETS:
                pwr += 1
                up = net != "GND"
                rot = {(0, -1): 0, (0, 1): 180, (-1, 0): 90, (1, 0): 270}[(dx, dy)] if up else \
                      {(0, 1): 0, (0, -1): 180, (-1, 0): 270, (1, 0): 90}[(dx, dy)]
                d.power.append((net, x1, y1, rot, f"#PWR{pwr:02d}", (dx, dy)))
            else:
                angle = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(dx, dy)]
                d.labels.append((net, x1, y1, angle))
    for net, (paths, (lx, ly), angle) in DIRECT.items():
        for path in paths:
            d.wires += list(zip(path, path[1:]))
            if path is not paths[0]:
                d.junctions.append(path[0])
        d.labels.append((net, lx, ly, angle))
    for i, (net, (x, y)) in enumerate(FLAGS.items(), 1):
        pwr += 1
        up = net != "GND"
        d.power.append((net, x, y, 0, f"#PWR{pwr:02d}", (0, -1) if up else (0, 1)))
        fy = y - 2 * G if not up else y + 2 * G
        d.wires.append(((x, y), (x, fy)))
        d.power.append(("PWR_FLAG", x, fy, 0 if not up else 180, f"#FLG{i:02d}", (0, 1) if up else (0, -1)))
    for i, note in enumerate(NOTES):
        d.texts.append((note, NOTES_AT[0], NOTES_AT[1] + i * 2.2))
    return d


def nets_from_drawing(d):
    """Connections as drawn: union of pin ends, wire ends, labels and power symbols."""
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        parent[find(a)] = find(b)

    key = lambda x, y: (round(x, 3), round(y, 3))  # noqa: E731
    for a, b in d.wires:
        union(key(*a), key(*b))
    for net, x, y, _ in d.labels:
        union(key(x, y), ("net", net))
    for net, x, y, _, _, _ in d.power:
        if net != "PWR_FLAG":
            union(key(x, y), ("net", net))
    for part in PARTS:
        for pin in part.sym.pins:
            union(key(*part.pin_point(pin)), ("pin", part.ref, pin.name))
    groups = {}
    for node in list(parent):
        if node[0] == "pin":
            groups.setdefault(find(node), set()).add(f"{node[1]}.{node[2]}")
    named = {}
    for node in list(parent):
        if node[0] == "net":
            named[find(node)] = node[1]
    return {named.get(root, "?"): members for root, members in groups.items()}


def write(d, path=OUT):
    out = [f'(kicad_sch (version 20231120) (generator "aquasentinel_generate") (generator_version "8.0") '
           f'(uuid "{ROOT_UUID}") (paper "A3")',
           '(title_block (title "AquaSentinel - wiring") (date "2026-12-01") (rev "v2") '
           '(company "AquaSentinel team") (comment 1 "Arduino UNO Q, 12 V supply, fuse, main switch, valve, pump, DS18B20, buzzer, button") '
           '(comment 2 "Generated by hardware/wiring/kicad/generate.py; edit the script, not this file"))',
           "(lib_symbols " + " ".join(s.sexpr() for s in SYMBOLS.values()) + ")"]
    for lib_id, ref, value, x, y, rot, numbers in d.instances:
        sym = next(s for s in SYMBOLS.values() if s.lib_id == lib_id)
        pins = " ".join(f'(pin "{n}" (uuid "{uid(ref, "pin", n)}"))' for n in numbers)
        if sym.fields == "right":
            side = 5.08 if sym.name == "NPN" else 3.81
            ref_at, value_at, just = (x + side, y - 1.27), (x + side, y + 1.27), " (justify left)"
        elif sym.fields == "left":
            side = x - sym.half_w - 1.27
            ref_at, value_at, just = (side, y - 1.27), (side, y + 1.27), " (justify right)"
        elif sym.fields == "above_right":
            top = y - sym.half_h - 1.27
            ref_at, value_at, just = (x + 2.54, top - 2.2), (x + 2.54, top), " (justify left bottom)"
        else:
            top = max(p.y for p in sym.pins) if sym.pins else 0
            ref_at, value_at, just = (x, y - top - 5.5), (x, y - top - 3.6), ""
        out.append(
            f'(symbol (lib_id "{lib_id}") (at {num(x)} {num(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) '
            f'(on_board yes) (dnp no) (uuid "{uid(ref)}") '
            f'(property "Reference" "{ref}" (at {num(ref_at[0])} {num(ref_at[1])} 0) {font(1.27, just)}) '
            f'(property "Value" "{value}" (at {num(value_at[0])} {num(value_at[1])} 0) {font(1.27, just)}) '
            f'(property "Footprint" "" (at {num(x)} {num(y)} 0) {font(1.27, " hide")}) '
            f'(property "Datasheet" "" (at {num(x)} {num(y)} 0) {font(1.27, " hide")}) {pins} '
            f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')
    for net, x, y, rot, ref, (dx, dy) in d.power:
        lib_id = SYMBOLS[net].lib_id
        reach = 3.6 if dy else 3.3
        lx, ly = x + dx * reach, y + dy * reach + (0.5 if dy > 0 else 0)
        just = "" if dy else (" (justify left)" if dx > 0 else " (justify right)")
        out.append(
            f'(symbol (lib_id "{lib_id}") (at {num(x)} {num(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom no) '
            f'(on_board yes) (dnp no) (uuid "{uid(ref)}") '
            f'(property "Reference" "{ref}" (at {num(x)} {num(y)} 0) {font(1.27, " hide")}) '
            f'(property "Value" "{net}" (at {num(lx)} {num(ly)} 0) {font(1.0, just if net != "PWR_FLAG" else " hide")}) '
            f'(property "Footprint" "" (at {num(x)} {num(y)} 0) {font(1.27, " hide")}) '
            f'(property "Datasheet" "" (at {num(x)} {num(y)} 0) {font(1.27, " hide")}) (pin "1" (uuid "{uid(ref, "pin")}")) '
            f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')
    for i, ((x1, y1), (x2, y2)) in enumerate(d.wires):
        out.append(f'(wire (pts (xy {num(x1)} {num(y1)}) (xy {num(x2)} {num(y2)})) (stroke (width 0) (type default)) '
                   f'(uuid "{uid("wire", i)}"))')
    for i, (x, y) in enumerate(d.junctions):
        out.append(f'(junction (at {num(x)} {num(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid("junction", i)}"))')
    for i, (net, x, y, angle) in enumerate(d.labels):
        justify = "left" if angle in (0, 90) else "right"
        out.append(f'(label "{net}" (at {num(x)} {num(y)} {angle}) (fields_autoplaced yes) '
                   f'(effects (font (size 1.27 1.27)) (justify {justify} bottom)) (uuid "{uid("label", i)}"))')
    for i, (t, x, y) in enumerate(d.texts):
        out.append(f'(text "{t}" (exclude_from_sim no) (at {num(x)} {num(y)} 0) '
                   f'(effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid("text", i)}"))')
    out.append('(sheet_instances (path "/" (page "1"))))')
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    folder = path.parent
    # The parts as a real symbol library, registered for this project only, so the schematic
    # opens and edits cleanly in KiCad on any computer without extra library setup.
    library = ['(kicad_symbol_lib (version 20231120) (generator "aquasentinel_generate") (generator_version "8.0")']
    library += [s.sexpr(in_library=True) for s in SYMBOLS.values()]
    (folder / f"{PROJECT}.kicad_sym").write_text("\n".join(library) + ")\n", encoding="utf-8", newline="\n")
    (folder / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "aquasentinel") (type "KiCad") '
        '(uri "${KIPRJMOD}/aquasentinel.kicad_sym") (options "") (descr "AquaSentinel parts"))\n)\n',
        encoding="utf-8", newline="\n")
    (path.with_suffix(".kicad_pro")).write_text(
        '{\n  "meta": {\n    "filename": "aquasentinel.kicad_pro",\n    "version": 1\n  }\n}\n',
        encoding="utf-8", newline="\n")


def kicad_cli():
    """kicad-cli from $KICAD_CLI, the PATH, or KiCad's usual Windows install folders."""
    candidates = [os.environ.get("KICAD_CLI"), shutil.which("kicad-cli")]
    for base in (os.environ.get("LOCALAPPDATA"), os.environ.get("ProgramFiles")):
        if base:
            for version in ("10.0", "9.0", "8.0"):
                candidates += [str(Path(base) / sub / version / "bin" / "kicad-cli.exe") for sub in ("Programs/KiCad", "KiCad")]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise SystemExit("kicad-cli not found: install KiCad, or set KICAD_CLI")


def export():
    """KiCad ERC (any error or warning stops it), then PDF and SVG, and a PNG for the docs."""
    cli = kicad_cli()
    sch = str(OUT)
    report = HERE / "erc.rpt"
    result = subprocess.run([cli, "sch", "erc", "--severity-all", "--exit-code-violations", "-o", str(report), sch])
    text = report.read_text(encoding="utf-8")
    report.unlink()
    if result.returncode != 0:
        raise SystemExit(f"KiCad ERC found problems:\n{text}")
    print("KiCad ERC: 0 errors, 0 warnings")
    subprocess.run([cli, "sch", "export", "pdf", "-o", str(HERE / f"{PROJECT}.pdf"), sch], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run([cli, "sch", "export", "svg", "--exclude-drawing-sheet", "-o", str(HERE), sch], check=True,
                   stdout=subprocess.DEVNULL)
    (HERE / f"{PROJECT}.kicad_prl").unlink(missing_ok=True)  # KiCad's local view settings
    try:
        import pymupdf
    except ImportError:
        print("PNG skipped: pip install pymupdf")
        return
    pymupdf.open(HERE / f"{PROJECT}.pdf")[0].get_pixmap(dpi=150).save(HERE / f"{PROJECT}.png")
    print(f"exported {PROJECT}.pdf, {PROJECT}.svg, {PROJECT}.png")


def main():
    d = build()
    drawn = nets_from_drawing(d)
    expected = {net: set(members) for net, members in NETS.items()}
    if drawn != expected:
        raise SystemExit(f"drawing does not match NETS:\n drawn {drawn}\n expected {expected}")
    write(d)
    print(f"wrote {OUT.relative_to(HERE.parents[2])}: {len(PARTS)} parts, {len(NETS)} nets, {len(d.wires)} wires")
    if "--export" in sys.argv[1:]:
        export()


if __name__ == "__main__":
    main()
