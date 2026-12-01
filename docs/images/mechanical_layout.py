"""Side-view sketch of the bench layout (docs/mekanik-entegrasyon.md). Not to scale.

    python docs/images/mechanical_layout.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parent / "mekanik-yerlesim.png"


def block(ax, x, y, w, h, text, color, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=color, ec="0.2", lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def main():
    fig, ax = plt.subplots(figsize=(12, 6.2))
    water = "#d6eaf8"
    # table and drip tray
    ax.add_patch(Rectangle((0, -3), 118, 3, fc="0.75"))
    ax.add_patch(Rectangle((2, 0), 84, 4, fc="none", ec="tab:blue", lw=1.5))
    ax.text(44, 1.2, "damlama tepsisi (ıslak bölge)", ha="center", fontsize=8, color="tab:blue")

    block(ax, 5, 4.5, 12, 9, "numune\nkabı", water)
    block(ax, 22, 6, 9, 5, "NC valf\n(beklemede)", "#fdebd0")
    block(ax, 35, 6, 11, 5, "peristaltik\npompa", "#fdebd0")
    ax.add_patch(Rectangle((33, 4), 15, 2, fc="0.6"))
    ax.text(40.5, 4.6, "yumuşak ped", ha="center", fontsize=6)
    # holder + cell + camera under the light cabinet
    ax.add_patch(Rectangle((52, 4), 20, 1, fc="#fcf3cf", ec="0.3"))
    ax.text(62, 4.25, "LED panel", ha="center", fontsize=6)
    ax.add_patch(Rectangle((53, 5), 18, 1, fc="0.8", ec="0.3"))
    ax.add_patch(Rectangle((56, 6), 12, 1.6, fc=water, ec="0.2"))
    ax.text(62, 6.6, "hücre", ha="center", fontsize=7)
    ax.add_patch(Rectangle((69, 5), 2, 18, fc="0.8", ec="0.3"))
    ax.add_patch(Rectangle((58, 15), 12, 1.5, fc="#f5b041", ec="0.3"))
    ax.text(64, 17.5, "kamera", ha="center", fontsize=7)
    ax.add_patch(Rectangle((50, 4), 24, 22, fc="none", ec="k", lw=1.5, ls="--"))
    ax.text(62, 24.5, "siyah mat ışık kabini", ha="center", fontsize=8)

    block(ax, 78, 0.5, 8, 7, "atık\nkabı", "#e8daef")
    # tubes
    tube = dict(color="tab:blue", lw=1.6)
    ax.plot([11, 11, 22], [12, 15, 15], **tube)
    ax.plot([22, 22], [15, 11], **tube)
    ax.plot([31, 35], [8.5, 8.5], **tube)
    ax.plot([46, 50, 50, 56], [8.5, 8.5, 6.8, 6.8], **tube)
    ax.plot([68, 75, 75, 82, 82], [6.8, 6.8, 12, 12, 8.6], **tube)
    ax.text(75.5, 12.6, "sifon kırıcı tepe\n(hücreden yüksek)", fontsize=7, color="tab:blue")
    ax.text(82.4, 8.7, "uç açık, sıvının üstünde", fontsize=6, color="tab:blue")
    ax.annotate("akış →", (40, 13), fontsize=8, color="tab:blue")

    # electronics, dry side, higher
    ax.add_patch(Rectangle((92, 0), 24, 14, fc="0.85", ec="0.3"))
    ax.text(104, 7, "raf / kutu\n(tepsiden yüksek)", ha="center", fontsize=7)
    block(ax, 94, 15, 20, 9, "elektronik kutusu\nUNO Q · MOSFET · sigorta\n12 V adaptör", "#d5f5e3")
    ax.plot([46, 48, 48, 86, 88.5, 91, 96], [10, 10, 28.5, 28.5, 13, 13, 15], color="tab:red", lw=1.2)
    ax.text(88.5, 11.4, "damla halkası", fontsize=7, color="tab:red", ha="center")
    ax.text(68, 29, "pompa/valf kabloları (12 V)", fontsize=7, color="tab:red", ha="center")
    ax.annotate("", (91, -3.6), (50, -3.6), arrowprops=dict(arrowstyle="<->", color="0.3"))
    ax.text(70.5, -3.2, "≥ 30 cm yatay mesafe", ha="center", fontsize=8)

    ax.set_xlim(-2, 120)
    ax.set_ylim(-5, 31)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("AquaSentinel tezgâh yerleşimi (yandan, ölçeksiz)", fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT, dpi=120)
    print(OUT.name)


if __name__ == "__main__":
    main()
