"""Electronics enclosure v2 and the integrated-device assembly: build both and run their checks."""

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytest.importorskip("manifold3d")
pytest.importorskip("trimesh")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_enclosure_builds_and_passes_checks():
    enc = _load("enclosure", ROOT / "hardware/enclosure/enclosure.py")
    p, base, lid, plate, foot = enc.build_all()
    enc.check(p, base, lid, plate, foot)
    # printed base starts on the bed
    assert abs(enc.base_for_printing(base, p).bounding_box()[2]) < 1e-6
    # every unmeasured size is listed for the team
    assert len(p.measure) >= 5


def test_enclosure_rejects_overlapping_layout():
    enc = _load("enclosure", ROOT / "hardware/enclosure/enclosure.py")
    p = enc.Params(power_board=(100.0, 52.0, 150.0, 102.0))
    with pytest.raises(ValueError, match="overlaps"):
        p.validate()


def test_assembly_integration_checks():
    asm = _load("assembly", ROOT / "hardware/assembly/assembly.py")
    L, ep, parts, ports, konu1 = asm.build()
    results = asm.check(L, ep, parts, ports)
    names = {r[0] for r in results}
    assert "box floor raised off the plate" in names
    assert "pump at least 20 mm from the camera holder" in names
    assert all(ok for _, ok, _ in results)


def test_assembly_rejects_box_inside_tray():
    asm = _load("assembly", ROOT / "hardware/assembly/assembly.py")
    L = asm.Layout(box_gap=-150.0)
    L_, ep, parts, ports, _ = asm.build(L)
    with pytest.raises(AssertionError):
        asm.check(L_, ep, parts, ports)
