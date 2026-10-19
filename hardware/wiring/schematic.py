"""Draw the AquaSentinel wiring schematic (draft).

Net labels (TEMP, +12V, ...) connect the blocks: every tag with the same name
is the same wire. The connection table in README.md is the source of truth;
keep both in sync.

    pip install schemdraw matplotlib
    python hardware/wiring/schematic.py
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

OUT = Path(__file__).resolve().parent


def net(d, at, name, direction="left", length=0.8):
    """Short wire from a pin ending in a net-label tag."""
    d += getattr(elm.Line().at(at).length(length), direction)()
    d += getattr(elm.Tag(), direction)().label(name, fontsize=11)


def note(d, xy, text, halign="left", size=10):
    d += elm.Label().at(xy).label(text, fontsize=size, halign=halign)


def low_side_channel(d, x, y, load, load_label, gate_net, module_label):
    """+12V -> load (with flyback diode) -> D4184 MOSFET module -> GND, gate from an MCU pin."""
    d += elm.Vdd().at((x, y)).label("+12V")
    d += (ld := load.down().at((x, y)).length(3))
    note(d, (x - 0.6, y - 1.5), load_label, halign="right")
    # Flyback diode across the load, cathode (stripe) at +12 V.
    d += elm.Line().at((x, y)).to((x + 1.8, y))
    d += elm.Diode().at((x + 1.8, ld.end[1])).to((x + 1.8, y))
    note(d, (x + 2.1, y - 1.5), "1N5819")
    d += elm.Line().at((x + 1.8, ld.end[1])).to(ld.end)
    d += elm.Dot().at(ld.end)
    d += elm.Line().down(0.6).at(ld.end)
    d += (q := elm.NFet().theta(0).reverse().anchor("drain"))
    d += elm.Ground().at(q.source)
    d += elm.Line().left(1.8).at(q.gate)
    d += elm.Dot()
    gate_node = d.here
    d += elm.Resistor().down().length(2.4)
    note(d, (gate_node[0] + 0.3, gate_node[1] - 1.2), "10 kΩ\npull-down", size=9)
    d += elm.Ground()
    net(d, gate_node, gate_net, "left", 1.0)
    d += elm.EncircleBox([q], padx=0.5, pady=0.4).linestyle("--")
    note(d, (x + 0.6, q.source[1] - 1.4), module_label, size=9)


def main():
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11)

        # --- Arduino UNO Q header --------------------------------------------------
        uno = elm.Ic(
            pins=[
                elm.IcPin(name="VIN", side="left", anchorname="VIN"),
                elm.IcPin(name="5V", side="left", anchorname="P5V"),
                elm.IcPin(name="3.3V", side="left", anchorname="P3V3"),
                elm.IcPin(name="GND", side="left", anchorname="GND"),
                elm.IcPin(name="D2", side="right", anchorname="D2"),
                elm.IcPin(name="D4", side="right", anchorname="D4"),
                elm.IcPin(name="D5", side="right", anchorname="D5"),
                elm.IcPin(name="D6", side="right", anchorname="D6"),
                elm.IcPin(name="D7", side="right", anchorname="D7"),
            ],
            pinspacing=0.9,
            edgepadW=1.6,
            edgepadH=0.6,
        ).label("Arduino\nUNO Q", fontsize=13)
        d += uno.at((0, 0))
        net(d, uno.VIN, "+12V")
        net(d, uno.P5V, "+5V")
        net(d, uno.P3V3, "+3.3V")
        d += elm.Line().left(0.8).at(uno.GND)
        d += elm.Ground()
        for pin, name in (("D2", "TEMP"), ("D4", "BTN"), ("D5", "VALVE"), ("D6", "PUMP"), ("D7", "BUZZ")):
            net(d, getattr(uno, pin), name, "right")

        # --- 12 V input ------------------------------------------------------------
        d += (src := elm.SourceV().up().at((-8, -4)).length(3))
        d += elm.Vdd().at(src.end).label("+12V")
        d += elm.Ground().at(src.start)
        note(d, (-7.2, -2.5), "12 V 3 A adapter\n5.5×2.1 mm jack")

        # --- Valve and pump channels -----------------------------------------------
        low_side_channel(d, 14, 3, elm.Inductor2(loops=3), "Solenoid valve\n12 V, normally closed",
                         "VALVE", "D4184 module #1")
        low_side_channel(d, 23, 3, elm.Motor(), "Peristaltic\npump 12 V", "PUMP", "D4184 module #2")

        # --- Buzzer ----------------------------------------------------------------
        d += elm.Vdd().at((14, -8)).label("+5V")
        d += (bz := elm.RBox().down().at((14, -8)).length(2.4).label("BZ", loc="center", fontsize=9))
        note(d, (14.8, -9.2), "Active buzzer\nTMB12A05\n(+ to +5V)")
        d += elm.Line().down(0.5).at(bz.end)
        d += (t := elm.BjtNpn(circle=True).theta(0).anchor("collector"))
        d += elm.Ground().at(t.emitter)
        d += elm.Resistor().left().at(t.base).length(2.4).label("1 kΩ")
        net(d, d.here, "BUZZ", "left", 0.5)
        note(d, (14.8, t.emitter[1] + 0.3), "BC337 / 2N2222", size=9)

        # --- Reset button ----------------------------------------------------------
        btn_top = (23, -8)
        net(d, btn_top, "BTN", "left", 0.5)
        d += elm.Button().down().at(btn_top).length(2.4)
        d += elm.Ground()
        note(d, (23.8, -9.2), "Reset button\n(16 mm)")

        # --- DS18B20 temperature probe ---------------------------------------------
        # Left-side IC pins are listed bottom to top.
        probe = elm.Ic(
            pins=[
                elm.IcPin(name="GND", side="left", anchorname="GND"),
                elm.IcPin(name="DQ", side="left", anchorname="DQ"),
                elm.IcPin(name="VDD", side="left", anchorname="VDD"),
            ],
            size=(3.2, 3.6),
            pinspacing=1.0,
        ).label("DS18B20", loc="center", fontsize=11, ofst=(0.4, 0))
        d += probe.at((0, -12)).theta(0)
        note(d, (3.6, -10.2), "Waterproof probe\nVDD red · DQ yellow\nGND black\n(check your cable)", size=9)
        d += elm.Line().left(2.4).at(probe.VDD)
        d += elm.Dot()
        vdd_node = d.here
        d += elm.Line().up(0.6)
        d += elm.Vdd().label("+3.3V")
        d += elm.Line().left(2.4).at(probe.DQ)
        d += elm.Dot()
        dq_node = d.here
        d += elm.Resistor().at(dq_node).to(vdd_node)
        note(d, (dq_node[0] + 0.3, (dq_node[1] + vdd_node[1]) / 2), "4.7 kΩ", size=9)
        net(d, dq_node, "TEMP", "left", 1.0)
        d += elm.Line().left(0.6).at(probe.GND)
        d += elm.Ground()

        note(d, (-8, -17), "Draft for prototyping. Tags with the same name are the same net. All grounds are common.")

        d.save(str(OUT / "schematic.svg"))
        d.save(str(OUT / "schematic.png"), dpi=110)
    print(f"wrote {OUT / 'schematic.svg'} and schematic.png")


if __name__ == "__main__":
    main()
