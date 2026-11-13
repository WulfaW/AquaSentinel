"""hardware/wiring/kicad/generate.py: the drawn schematic connects exactly what the wiring table says."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hardware" / "wiring" / "kicad"))
import generate  # noqa: E402


def test_drawing_connects_exactly_the_nets():
    drawn = generate.nets_from_drawing(generate.build())
    assert drawn == {net: set(members) for net, members in generate.NETS.items()}


def test_every_pin_is_used_once():
    used = [m for members in generate.NETS.values() for m in members]
    assert len(used) == len(set(used))
    pins = {f"{p.ref}.{pin.name}" for p in generate.PARTS for pin in p.sym.pins}
    assert set(used) == pins


def test_nets_match_the_wiring_readme():
    """Pin map in hardware/wiring/README.md: UNO Q pin -> net."""
    readme = (ROOT / "hardware" / "wiring" / "README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (VIN|GND|5V|3\.3V|D\d) \| (\S+) \|", readme, re.M)
    assert len(rows) == 9
    for pin, net in rows:
        pin = {"3.3V": "3V3"}.get(pin, pin)
        net = {"+3.3V": "+3V3"}.get(net, net)
        assert f"A1.{pin}" in generate.NETS[net], (pin, net)


def test_safety_parts_present():
    nets = generate.NETS
    assert "R1.1" in nets["VALVE"] and "R1.2" in nets["GND"]  # pull-down keeps the valve closed at boot
    assert "R2.1" in nets["PUMP"] and "R2.2" in nets["GND"]
    assert "D1.K" in nets["VALVE_COIL+"] and "D1.A" in nets["VALVE_COIL-"]  # flyback, stripe to OUT+
    assert "D2.K" in nets["PUMP_MOTOR+"] and "D2.A" in nets["PUMP_MOTOR-"]


def test_committed_file_is_up_to_date(tmp_path):
    out = tmp_path / "aquasentinel.kicad_sch"
    generate.write(generate.build(), out)
    assert out.read_bytes() == (ROOT / "hardware" / "wiring" / "kicad" / "aquasentinel.kicad_sch").read_bytes()
