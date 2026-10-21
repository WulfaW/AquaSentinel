"""The LED matrix pictures in app/sketch/sketch.ino must be exactly 13 x 8."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "matrix_preview.py"
spec = importlib.util.spec_from_file_location("matrix_preview", SCRIPT)
matrix_preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(matrix_preview)


def test_sketch_has_valid_pictures_for_every_state():
    art = matrix_preview.load_art()
    assert set(art) == {"OK", "ALARM", "FAIL"}


def test_malformed_picture_is_rejected(tmp_path):
    bad = tmp_path / "sketch.ino"
    bad.write_text('const char *const ART_X[8] = {\n' + '  "#############",\n' * 7 + '  "####",\n};\n')
    with pytest.raises(ValueError, match="ART_X row 7"):
        matrix_preview.load_art(bad)
