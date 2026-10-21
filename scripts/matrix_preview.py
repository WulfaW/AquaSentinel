"""Check and preview the LED matrix pictures defined in app/sketch/sketch.ino.

Reads every `const char *const ART_<NAME>[8] = {...}` block, checks it is
exactly 8 rows of 13 characters using only '#' and '.', and draws them as an
image of the board's 13 x 8 matrix.

    python scripts/matrix_preview.py                 # check + write docs/images/led-matrix-states.png
    python scripts/matrix_preview.py --check         # check only
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKETCH = ROOT / "app" / "sketch" / "sketch.ino"
OUT = ROOT / "docs" / "images" / "led-matrix-states.png"
WIDTH, HEIGHT = 13, 8
CAPTIONS = {
    "OK": "NORMAL: steady",
    "ALARM": "ALARM: fast blink",
    "FAIL": "FAILSAFE: slow blink",
}

ART_BLOCK = re.compile(r"const char \*const ART_(\w+)\[8\]\s*=\s*\{(.*?)\};", re.S)


def load_art(sketch: Path = SKETCH) -> dict[str, list[str]]:
    source = sketch.read_text(encoding="utf-8")
    art = {name: re.findall(r'"([^"]*)"', body) for name, body in ART_BLOCK.findall(source)}
    if not art:
        raise ValueError(f"no ART_ blocks found in {sketch}")
    for name, rows in art.items():
        if len(rows) != HEIGHT:
            raise ValueError(f"ART_{name}: {len(rows)} rows, expected {HEIGHT}")
        for i, row in enumerate(rows):
            if len(row) != WIDTH or set(row) - {"#", "."}:
                raise ValueError(f"ART_{name} row {i}: {row!r} must be {WIDTH} characters of '#' and '.'")
    return art


def render(art: dict[str, list[str]], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(art), figsize=(3.6 * len(art), 2.9), facecolor="#14181d")
    for ax, (name, rows) in zip(axes, art.items()):
        ax.set_facecolor("#14181d")
        for y, row in enumerate(rows):
            for x, cell in enumerate(row):
                on = cell == "#"
                ax.add_patch(plt.Circle((x, -y), 0.34, color="#e9f2ff" if on else "#2a313a"))
                if on:
                    ax.add_patch(plt.Circle((x, -y), 0.48, color="#7fb2ff", alpha=0.25))
        ax.set_xlim(-0.8, WIDTH - 0.2)
        ax.set_ylim(-HEIGHT + 0.2, 0.8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(CAPTIONS.get(name, name), color="#d7dee6", fontsize=11)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true", help="only validate the pictures")
    args = p.parse_args()
    try:
        art = load_art()
    except ValueError as err:
        sys.exit(f"error: {err}")
    print(f"{len(art)} pictures OK: {', '.join(art)}")
    if not args.check:
        render(art, OUT)
        print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
