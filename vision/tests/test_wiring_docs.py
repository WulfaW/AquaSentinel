"""Wiring docs stay consistent: the beginner guide's pictures exist and it covers the open physical checks."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "hardware" / "wiring" / "README.md"
GUIDE = ROOT / "docs" / "ekip" / "09-elektronik-montaj.md"


def test_guide_images_exist():
    text = GUIDE.read_text(encoding="utf-8")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+\.png)\)", text)
    assert len(images) >= 4
    for rel in images:
        assert (GUIDE.parent / rel).resolve().is_file(), rel


def test_guide_covers_every_measured_check():
    checks = set(re.findall(r"^\| (E\d+) \|", README.read_text(encoding="utf-8"), re.M))
    assert {f"E{i}" for i in range(1, 11)} <= checks
    guide = GUIDE.read_text(encoding="utf-8")
    # E10 is a visual check of the fuse position, covered by step 4's table.
    for check in sorted(checks - {"E10"}):
        assert re.search(rf"\b{check}\b", guide), check


def test_no_pwm_claim_for_the_pump():
    """The pump is switched on/off (safety.h pulses it); docs must not say it is PWM-driven."""
    for path in (ROOT / "hardware" / "bom.md", README, GUIDE, ROOT / "docs" / "ekip" / "03-kablolama.md"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "pump" in line.lower() or "pompa" in line.lower():
                assert not re.search(r"\bPWM[- ](driven|ile)|, PWM \|", line), (path.name, line)
