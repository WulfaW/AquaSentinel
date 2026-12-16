"""Pictures for the beginner assembly guide (docs/ekip/09-elektronik-montaj.md).

    python hardware/wiring/images/assembly_figures.py

Drawn from the connection table in hardware/wiring/README.md (the source of truth); labels are
Turkish because the guide is. Needs only matplotlib. Writes the PNGs next to this file.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
RED, BLACK, BLUE, GREY, ORANGE = "#c62828", "#212121", "#1565c0", "#757575", "#ef6c00"
THICK, THIN = 4.0, 1.6
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.hashsalt": "aquasentinel",
                     "path.simplify": False})


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w * 10)
    ax.set_ylim(0, h * 10)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def block(ax, x, y, w, h, title, sub="", color="#eceff1", edge=BLACK, size=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=color, ec=edge, lw=1.4))
    ax.text(x + w / 2, y + h / 2 + (1.6 if sub else 0), title, ha="center", va="center", fontsize=size, weight="bold")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 2.2, sub, ha="center", va="center", fontsize=size - 2, color="#424242")


def wire(ax, pts, color, lw):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=1)


def dot(ax, x, y, color):
    ax.plot(x, y, "o", color=color, ms=7, zorder=3)


def save(fig, name):
    fig.savefig(HERE / name, dpi=130, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)
    print("wrote", (HERE / name).name)


def power():
    """Jack -> fuse -> board VIN (always on) and main switch -> modules; star ground."""
    fig, ax = canvas(13, 7.2)
    block(ax, 2, 44, 16, 12, "12 V 3 A", "adaptör")
    block(ax, 24, 44, 13, 12, "DC jak", "5,5×2,1 mm")
    block(ax, 44, 46, 14, 8, "3 A sigorta", "5×20 cam", color="#fff3e0")
    block(ax, 76, 56, 22, 10, "UNO Q  VIN", "hep açık (7–24 V)", color="#e3f2fd")
    block(ax, 66, 30, 16, 9, "Ana şalter", "KCD4", color="#fff3e0")
    block(ax, 96, 36, 22, 9, "Modül #1 DC+", "valf (D5)", color="#e8f5e9")
    block(ax, 96, 22, 22, 9, "Modül #2 DC+", "pompa (D6)", color="#e8f5e9")
    block(ax, 98, 8, 18, 8, "C1 1000 µF", "uzun bacak +", color="#f3e5f5", size=9)
    wire(ax, [(18, 50), (24, 50)], BLACK, THICK)
    wire(ax, [(37, 52), (44, 52)], RED, THICK)
    wire(ax, [(58, 50), (62, 50), (62, 61), (76, 61)], RED, THIN + 0.8)
    wire(ax, [(62, 50), (62, 34.5), (66, 34.5)], RED, THICK)
    wire(ax, [(82, 34.5), (88, 34.5), (88, 40.5), (96, 40.5)], ORANGE, THICK)
    wire(ax, [(88, 34.5), (88, 26.5), (96, 26.5)], ORANGE, THICK)
    wire(ax, [(88, 26.5), (88, 12), (98, 12)], ORANGE, THIN + 0.8)
    dot(ax, 62, 50, RED)
    dot(ax, 88, 34.5, ORANGE)
    dot(ax, 88, 26.5, ORANGE)
    ax.text(63.5, 52.5, "+12V", color=RED, fontsize=9, weight="bold")
    ax.text(84, 42, "+12V_SW", color=ORANGE, fontsize=9, weight="bold")
    ax.text(40.5, 55, "+", color=RED, fontsize=12, weight="bold")
    # star ground
    gx, gy = 50, 6
    ax.add_patch(Rectangle((gx - 7, gy - 3), 14, 6, fc="#cfd8dc", ec=BLACK, lw=1.4))
    ax.text(gx, gy, "YILDIZ GND\n(tek klemens)", ha="center", va="center", fontsize=8, weight="bold")
    for pts in ([(30.5, 44), (30.5, 6), (43, 6)], [(78, 56), (78, 43.5), (54, 43.5), (54, 9)],
                [(118, 40.5), (122, 40.5), (122, 2), (57, 2), (57, 4)],
                [(118, 26.5), (121, 26.5), (121, 3)], [(116, 12), (121, 12)]):
        wire(ax, pts, BLACK, THICK if pts[0][0] != 78 else THIN + 0.8)
    ax.text(32, 18, "−", fontsize=14, weight="bold")
    ax.text(66, 41, "kart GND", fontsize=8, color=GREY)
    ax.text(100, 0.5, "modül DC− ve C1 −", fontsize=8, color=GREY)
    # legend
    lx, ly = 2, 28
    ax.text(lx, ly + 8, "Kablo:", weight="bold", fontsize=9)
    wire(ax, [(lx, ly + 4), (lx + 8, ly + 4)], RED, THICK)
    ax.text(lx + 10, ly + 4, "kalın ≥ 0,5 mm² (pompa/valf akımı)", va="center", fontsize=8)
    wire(ax, [(lx, ly), (lx + 8, ly)], RED, THIN + 0.8)
    ax.text(lx + 10, ly, "ince (kart, kondansatör)", va="center", fontsize=8)
    ax.text(lx, ly - 6, "Şalter kapalı: pompa ve valf\nenerjisiz, Linux açık kalır.", fontsize=8, color=BLUE)
    ax.set_title("1 · 12 V güç dağıtımı ve ortak toprak", fontsize=13, weight="bold", loc="left")
    save(fig, "01-guc-dagitimi.png")


def diode(ax, x, y, h, label_side="right"):
    """Vertical 1N4007 between y (bottom, anode) and y+h (top, cathode = stripe)."""
    ax.add_patch(Rectangle((x - 1.6, y + h * 0.25), 3.2, h * 0.5, fc="#424242", ec=BLACK))
    ax.add_patch(Rectangle((x - 1.6, y + h * 0.62), 3.2, h * 0.08, fc="#e0e0e0", ec="#e0e0e0"))
    wire(ax, [(x, y), (x, y + h * 0.25)], GREY, 1.4)
    wire(ax, [(x, y + h * 0.75), (x, y + h)], GREY, 1.4)


def module():
    """One MOSFET module (LR7843) with its load, flyback diode, 100 nF and the 10 k pull-down."""
    fig, ax = canvas(12.5, 7)
    mx, my, mw, mh = 40, 18, 34, 30
    ax.add_patch(Rectangle((mx, my), mw, mh, fc="#1e88e5", ec=BLACK, lw=1.6))
    ax.text(mx + mw / 2, my + mh / 2 + 2, "LR7843", color="white", ha="center", fontsize=14, weight="bold")
    ax.text(mx + mw / 2, my + mh / 2 - 3, "MOSFET modülü", color="white", ha="center", fontsize=9)
    terms = {"IN (PWM)": (mx, my + 20), "GND": (mx, my + 10), "+ (DC+)": (mx + 10, my + mh),
             "− (DC−)": (mx + 24, my + mh), "+ (OUT+)": (mx + mw, my + 20), "LOAD (OUT−)": (mx + mw, my + 10)}
    ax.text(mx + mw / 2, my - 3, "İki '+' kartta aynı tek uçtur", ha="center", fontsize=9, color=RED, weight="bold")
    for name, (x, y) in terms.items():
        ax.add_patch(Rectangle((x - 2, y - 2), 4, 4, fc="#4caf50", ec=BLACK, zorder=2))
        dx = -3 if x == mx else (3 if x == mx + mw else 0)
        dy = 4 if y == my + mh else 0
        ax.text(x + dx, y + (dy if dy else 4.5), name, ha="right" if dx < 0 else ("left" if dx > 0 else "center"),
                va="center", fontsize=8, color=BLACK, weight="bold", zorder=3)
    # power side
    wire(ax, [(mx + 10, my + mh + 2), (mx + 10, 62), (30, 62)], ORANGE, THICK)
    wire(ax, [(mx + 24, my + mh + 2), (mx + 24, 66), (30, 66)], BLACK, THICK)
    ax.text(29, 62, "+12V_SW (şalter çıkışı)", ha="right", va="center", fontsize=9, color=ORANGE, weight="bold")
    ax.text(29, 66, "yıldız GND", ha="right", va="center", fontsize=9)
    # signal side
    wire(ax, [(mx - 2, my + 20), (12, my + 20)], BLUE, THIN)
    wire(ax, [(mx - 2, my + 10), (12, my + 10)], BLACK, THIN)
    ax.text(11, my + 20, "UNO Q D5 (valf)\nveya D6 (pompa)", ha="right", va="center", fontsize=9, color=BLUE)
    ax.text(11, my + 10, "UNO Q GND", ha="right", va="center", fontsize=9)
    ax.add_patch(Rectangle((22, my + 12.5), 3, 5, fc="#d7ccc8", ec=BLACK))
    wire(ax, [(23.5, my + 20), (23.5, my + 17.5)], BLUE, THIN)
    wire(ax, [(23.5, my + 12.5), (23.5, my + 10)], BLACK, THIN)
    dot(ax, 23.5, my + 20, BLUE)
    dot(ax, 23.5, my + 10, BLACK)
    ax.text(26, my + 15, "10 kΩ\npull-down", fontsize=8, va="center")
    # load side
    lx = 102
    wire(ax, [(mx + mw + 2, my + 20), (lx, my + 20)], RED, THICK)
    wire(ax, [(mx + mw + 2, my + 10), (lx, my + 10)], BLACK, THICK)
    ax.add_patch(Rectangle((lx - 1, my + 8), 18, 14, fc="#fafafa", ec=BLACK, lw=1.4))
    ax.text(lx + 8, my + 15, "Pompa\nveya valf", ha="center", va="center", fontsize=9, weight="bold")
    ax.text(lx + 8, my + 24, "kırmızı/+ → OUT+", ha="center", fontsize=8)
    # diode and cap across OUT+/OUT-
    dx = 84
    diode(ax, dx, my + 10, 10)
    dot(ax, dx, my + 20, RED)
    dot(ax, dx, my + 10, BLACK)
    ax.annotate("1N4007: GRİ ÇİZGİ\nOUT+ tarafına", (dx + 1.6, my + 16.6), (dx - 10, my - 6), fontsize=8, color=RED,
                weight="bold", arrowprops=dict(arrowstyle="->", color=RED))
    cx = 93
    wire(ax, [(cx, my + 20), (cx, my + 15.8)], GREY, 1.4)
    wire(ax, [(cx, my + 14.2), (cx, my + 10)], GREY, 1.4)
    wire(ax, [(cx - 2.2, my + 15.8), (cx + 2.2, my + 15.8)], BLACK, 2.4)
    wire(ax, [(cx - 2.2, my + 14.2), (cx + 2.2, my + 14.2)], BLACK, 2.4)
    dot(ax, cx, my + 20, RED)
    dot(ax, cx, my + 10, BLACK)
    ax.annotate("100 nF seramik\n(yönü yok)", (cx + 2.2, my + 15), (cx + 2, my - 6), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=GREY))
    ax.text(2, 2, "Terminal adları markaya göre değişir; modülünüzün fotoğrafını Issue'ya ekleyin.\n"
            "OUT+ çoğu modülde DC+'ya bağlıdır, MOSFET OUT− tarafını keser (low-side).", fontsize=8, color=GREY)
    ax.set_title("2 · MOSFET modülü: yük, flyback diyot, 100 nF ve pull-down", fontsize=13, weight="bold", loc="left")
    save(fig, "02-mosfet-modulu.png")


def buzzer():
    """BC337 pinout (flat face) and the buzzer driver."""
    fig, ax = canvas(11, 6.2)
    # TO-92 seen from the flat face
    tx, ty = 14, 30
    ax.add_patch(Polygon([(tx - 7, ty), (tx + 7, ty), (tx + 7, ty + 12), (tx - 7, ty + 12)], fc="#424242", ec=BLACK))
    ax.text(tx, ty + 8, "BC337", color="white", ha="center", fontsize=9, weight="bold")
    ax.text(tx, ty + 3.5, "düz yüz\nsize bakıyor", color="white", ha="center", fontsize=6.5)
    for i, name in enumerate("CBE"):
        x = tx - 4.5 + i * 4.5
        wire(ax, [(x, ty), (x, ty - 12)], GREY, 2.2)
        ax.text(x, ty - 15, name, ha="center", fontsize=12, weight="bold", color=BLUE)
    ax.text(tx, ty - 21, "soldan sağa: C · B · E", ha="center", fontsize=9)
    ax.text(tx, ty - 25, "(2N2222 TO-92: E · B · C!)", ha="center", fontsize=8, color=RED)
    # circuit
    x0 = 44
    block(ax, x0 + 18, 46, 16, 8, "Buzzer", "TMB12A05", color="#fff8e1", size=9)
    wire(ax, [(x0 + 26, 54.5), (x0 + 26, 58), (x0 + 8, 58)], RED, THIN + 0.6)
    ax.text(x0 + 7, 58, "UNO Q 5V", ha="right", va="center", fontsize=9, color=RED)
    ax.text(x0 + 27, 55.5, "+", fontsize=11, weight="bold", color=RED)
    wire(ax, [(x0 + 26, 45.5), (x0 + 26, 36)], BLACK, THIN)
    ax.text(x0 + 27, 41, "− → C", fontsize=9)
    # transistor symbol
    qx, qy = x0 + 22, 30
    ax.add_patch(plt.Circle((qx + 1.5, qy), 5, fill=False, lw=1.4))
    wire(ax, [(qx, qy - 3), (qx, qy + 3)], BLACK, 2.4)
    wire(ax, [(qx, qy + 1), (x0 + 26, 36)], BLACK, THIN)
    wire(ax, [(qx, qy - 1), (x0 + 26, 24)], BLACK, THIN)
    wire(ax, [(x0 + 26, 24), (x0 + 26, 16)], BLACK, THIN)
    ax.text(x0 + 27, 21, "E → GND", fontsize=9)
    wire(ax, [(qx, qy), (x0 + 6, qy)], BLUE, THIN)
    ax.add_patch(Rectangle((x0 + 9, qy - 1.2), 6, 2.4, fc="#d7ccc8", ec=BLACK))
    ax.text(x0 + 12, qy + 2.5, "1 kΩ", ha="center", fontsize=8)
    ax.text(x0 + 5, qy, "UNO Q D7", ha="right", va="center", fontsize=9, color=BLUE)
    dot(ax, x0 + 18, qy, BLUE)
    wire(ax, [(x0 + 18, qy), (x0 + 18, qy - 4)], BLUE, THIN)
    ax.add_patch(Rectangle((x0 + 16.8, qy - 10), 2.4, 6, fc="#d7ccc8", ec=BLACK))
    wire(ax, [(x0 + 18, qy - 10), (x0 + 18, 16)], BLACK, THIN)
    ax.text(x0 + 14.5, qy - 7, "10 kΩ", ha="right", fontsize=8)
    wire(ax, [(x0 + 14, 16), (x0 + 30, 16)], BLACK, THICK)
    ax.text(x0 + 31, 16, "GND", va="center", fontsize=9, weight="bold")
    ax.text(x0 + 20, 49 - 40, "B → 1 kΩ → D7;  B → 10 kΩ → GND (açılışta susar)", fontsize=8, color=GREY, ha="center")
    ax.set_title("3 · Buzzer sürücüsü ve transistör bacakları", fontsize=13, weight="bold", loc="left")
    save(fig, "03-buzzer-transistor.png")


def layout():
    """Where things sit: wet parts low, electronics high and dry, drip loops."""
    fig, ax = canvas(12, 6.5)
    ax.add_patch(Rectangle((2, 4), 116, 3, fc="#b0bec5", ec=BLACK))
    ax.text(60, 5.5, "taşma tepsisi (tüm düzeneğin altında)", ha="center", va="center", fontsize=8)
    block(ax, 6, 8, 14, 14, "Numune", "kabı", color="#e1f5fe", size=9)
    block(ax, 26, 10, 12, 8, "Valf", "(model TBD)", color="#e1f5fe", size=9)
    block(ax, 44, 10, 14, 8, "Pompa", "NKP-DC-S10", color="#e1f5fe", size=9)
    block(ax, 64, 12, 16, 6, "Akış hücresi", color="#e1f5fe", size=9)
    block(ax, 102, 7.5, 13, 10, "Atık", "hücreden alçak", color="#e1f5fe", size=8)
    for pts in ([(20, 14), (26, 14)], [(38, 14), (44, 14)], [(58, 14), (64, 15)], [(80, 15), (102, 12)]):
        wire(ax, pts, "#4fc3f7", 3)
    block(ax, 70, 38, 40, 18, "Elektronik kutusu", "UNO Q, modüller, sigorta, şalter", color="#fff3e0")
    ax.add_patch(Rectangle((70, 30), 40, 8, fc="#d7ccc8", ec=BLACK))
    ax.text(90, 34, "yükseltici / raf", ha="center", va="center", fontsize=8)
    ax.text(90, 26, "ISLAK BÖLGENİN ÜSTÜNDE DEĞİL, YANINDA", ha="center", fontsize=8, color=RED, weight="bold")
    ax.plot([32, 32, 58, 62, 66, 70], [18.5, 50, 50, 41, 41, 48], color=BLACK, lw=1.6)
    ax.plot([51, 51, 56, 60.5, 66.5, 70], [18.5, 46, 46, 38, 38, 45], color=BLACK, lw=1.6)
    ax.annotate("damla döngüsü: kablonun en alçak noktası\nkutu girişinin ALTINDA, su damlası\nkutuya değil yere düşer",
                (63, 38), (2, 54), fontsize=8, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.set_title("4 · Yerleşim: su altta, elektronik kuru ve yüksekte", fontsize=13, weight="bold", loc="left")
    save(fig, "04-yerlesim.png")


if __name__ == "__main__":
    power()
    module()
    buzzer()
    layout()
