"""docs/images/how_it_works.py: the system diagram renders in both languages."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "images"))
import how_it_works  # noqa: E402


def test_both_languages_have_the_same_texts():
    en, tr = how_it_works.TEXT["en"], how_it_works.TEXT["tr"]
    assert en.keys() == tr.keys()
    assert len(en["linux_steps"]) == len(tr["linux_steps"]) == 4
    assert len(en["mcu_steps"]) == len(tr["mcu_steps"]) == 4


def test_diagram_renders(tmp_path):
    for lang in ("en", "tr"):
        stem = how_it_works.draw(lang, tmp_path)
        assert stem.with_suffix(".png").stat().st_size > 50_000
        assert "<svg" in stem.with_suffix(".svg").read_text(encoding="utf-8")[:500]


def test_committed_images_exist():
    for lang in ("en", "tr"):
        assert (ROOT / "docs" / "images" / f"how-it-works-{lang}.png").exists()
