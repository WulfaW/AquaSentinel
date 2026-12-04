"""Draw the "how it works" system diagram in English and Turkish.

    python docs/images/how_it_works.py

Writes docs/images/how-it-works-en.png/.svg and how-it-works-tr.png/.svg. All texts are in
TEXT below, English and Turkish side by side; keep them in step with the write-ups.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
plt.rcParams["svg.fonttype"] = "none"  # keep SVG text as text
plt.rcParams["svg.hashsalt"] = "aquasentinel"  # same SVG every run

COLORS = {
    "water": ("#e3f1fb", "#1f78b4"),
    "linux": ("#e3f5ef", "#12936f"),
    "mcu": ("#fdeee4", "#c0582a"),
    "cloud": ("#efe9fb", "#7a4fd0"),
    "alarm": ("#fde8e7", "#d6342c"),
    "plain": ("#ffffff", "#5b6772"),
}

TEXT = {
    "en": {
        "title": "AquaSentinel: how it works",
        "subtitle": "Water fleas (Daphnia magna) as a living toxicity sensor, watched by an Arduino UNO Q",
        "water_in": "Sample\nwater",
        "pump": "Peristaltic\npump",
        "cell": "Flow cell\nwith Daphnia",
        "camera": "Camera",
        "light": "LED light underneath",
        "valve": "Valve (NC)\nif fitted",
        "water_out": "Waste",
        "water_path": "WATER PATH",
        "board": "ARDUINO UNO Q",
        "linux": "Linux side · Qualcomm QRB2210 · Python",
        "linux_steps": [
            "Find and track every animal in each frame",
            "Every 10 s: swimming speed and activity",
            "Compare with the clean-water baseline;\npersistent change builds up evidence (CUSUM)",
            "Log, upload, alert the team",
        ],
        "mcu": "Microcontroller · STM32U585",
        "mcu_steps": [
            "Drives the pump (and valve)",
            "Buzzer, LED matrix, reset button",
            "Water temperature (DS18B20)",
            "No heartbeat for 6 s\n→ stops the water on its own",
        ],
        "bridge_right": "heartbeat every 2 s\nalarm · pump pulses",
        "bridge_left": "state ·\ntemperature",
        "frames": "frames",
        "open_close": "valve", "to_pump": "pump",
        "cloud": "CLOUD (free plans)",
        "db": "Supabase database",
        "db_note": "readings, events, camera image\nchecks every minute: device silent\nfor 5 min → alert",
        "dash": "Live dashboard",
        "dash_note": "public · Turkish / English\nteam login → reset request",
        "tg": "Telegram group (planned)",
        "tg_note": "alarm with photo, fail-safe,\nmonitoring lost, back to normal",
        "upload": "every 10 s\n(buffered offline)",
        "alerts": "alerts",
        "reset": "reset request (logged;\nrestart: button on device)",
        "silent": "device silent",
        "failsafe": "Fail-safe by design: boots with the water off · only the button on the device restarts it · "
                    "no heartbeat, no camera image or no animals in view → the water stops",
    },
    "tr": {
        "title": "AquaSentinel: nasıl çalışır?",
        "subtitle": "Arduino UNO Q tarafından izlenen canlı toksisite sensörü: su pireleri (Daphnia magna)",
        "water_in": "Numune\nsuyu",
        "pump": "Peristaltik\npompa",
        "cell": "Daphnia'lı\nakış hücresi",
        "camera": "Kamera",
        "light": "Altta LED ışık",
        "valve": "Vana (NC)\ntakılırsa",
        "water_out": "Atık",
        "water_path": "SU YOLU",
        "board": "ARDUINO UNO Q",
        "linux": "Linux tarafı · Qualcomm QRB2210 · Python",
        "linux_steps": [
            "Her karede her hayvanı bul ve izle",
            "10 saniyede bir: yüzme hızı ve aktivite",
            "Temiz su referansıyla karşılaştır;\nkalıcı değişim kanıt biriktirir (CUSUM)",
            "Kaydet, gönder, ekibi uyar",
        ],
        "mcu": "Mikrodenetleyici · STM32U585",
        "mcu_steps": [
            "Pompayı (ve vanayı) sürer",
            "Buzzer, LED matris, sıfırlama butonu",
            "Su sıcaklığı (DS18B20)",
            "6 sn \"hayattayım\" sinyali yoksa\n→ suyu kendi başına durdurur",
        ],
        "bridge_right": "2 sn'de bir \"hayattayım\"\nalarm · pompa aralığı",
        "bridge_left": "durum ·\nsıcaklık",
        "frames": "görüntü",
        "open_close": "vana", "to_pump": "pompa",
        "cloud": "BULUT (ücretsiz planlar)",
        "db": "Supabase veritabanı",
        "db_note": "ölçümler, olaylar, kamera görüntüsü\ndakikada bir kontrol: cihaz 5 dk\nsessiz kalırsa → uyarı",
        "dash": "Canlı panel",
        "dash_note": "herkese açık · Türkçe / İngilizce\nekip girişi → sıfırlama isteği",
        "tg": "Telegram grubu (planlanan)",
        "tg_note": "fotoğraflı alarm, güvenli mod,\nizleme kesildi, normale döndü",
        "upload": "10 sn'de bir\n(çevrimdışıyken biriktirir)",
        "alerts": "uyarılar",
        "reset": "sıfırlama isteği (kayıt;\nsu: cihazdaki düğme)",
        "silent": "cihaz sessiz",
        "failsafe": "Güvenli tasarım: su kapalı başlar · suyu yalnızca cihazdaki düğme yeniden başlatır · "
                    "sinyal, kamera görüntüsü ya da görünen hayvan yoksa → su durur",
    },
}


def box(ax, x, y, w, h, kind, title=None, body=None, title_size=11, body_size=9, radius=0.12, lw=1.6):
    fill, edge = COLORS[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                facecolor=fill, edgecolor=edge, linewidth=lw))
    if title and body:
        ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=title_size, weight="bold", color=edge)
        ax.text(x + w / 2, y + h - 0.6, body, ha="center", va="top", fontsize=body_size, color="#26313b",
                linespacing=1.35)
    elif title:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=title_size, weight="bold",
                color=edge, linespacing=1.2)


def arrow(ax, start, end, color="#5b6772", label=None, label_at=None, style="-|>", lw=1.8, ls="-", rad=0.0,
          size=8.5, ha="center"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=16, color=color, linewidth=lw,
                                 linestyle=ls, connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))
    if label:
        x, y = label_at or ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        ax.text(x, y, label, ha=ha, va="center", fontsize=size, color=color, linespacing=1.25,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.9))


def draw(lang, out_dir=HERE):
    t = TEXT[lang]
    fig = plt.figure(figsize=(16, 9.6))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9.6)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.4, 9.2, t["title"], fontsize=20, weight="bold", color="#0b6f8f", va="center")
    ax.text(0.4, 8.75, t["subtitle"], fontsize=11.5, color="#5b6772", va="center")

    # --- Arduino UNO Q: Linux side and microcontroller --------------------------
    box(ax, 0.4, 3.55, 10.6, 4.75, "plain", radius=0.18, lw=2.2)
    ax.text(0.65, 8.05, t["board"], fontsize=12, weight="bold", color="#26313b", va="center")
    lx, lw_, mx, mw, top, step_h, gap = 0.7, 4.6, 7.0, 3.75, 7.6, 0.78, 0.14
    mid = (lx + lw_ + mx) / 2  # between the two processors
    ax.text(lx + lw_ / 2, top + 0.05, t["linux"], ha="center", fontsize=10, weight="bold", color=COLORS["linux"][1])
    ax.text(mx + mw / 2, top + 0.05, t["mcu"], ha="center", fontsize=10, weight="bold", color=COLORS["mcu"][1])
    for i, s in enumerate(t["linux_steps"]):
        y = top - 0.25 - (i + 1) * step_h - i * gap
        box(ax, lx, y, lw_, step_h, "linux", s, title_size=9.2, radius=0.1, lw=1.2)
        if i:
            arrow(ax, (lx + lw_ / 2, y + step_h + gap), (lx + lw_ / 2, y + step_h), color=COLORS["linux"][1], lw=1.2)
    linux_bottom = y
    for i, s in enumerate(t["mcu_steps"]):
        y = top - 0.25 - (i + 1) * step_h - i * gap
        box(ax, mx, y, mw, step_h, "alarm" if i == 3 else "mcu", s, title_size=9.2, radius=0.1, lw=1.2)
    # Bridge between the two processors
    arrow(ax, (lx + lw_, 6.05), (mx, 6.05), color="#26313b", label=t["bridge_right"], label_at=(mid, 6.55), size=8.3)
    arrow(ax, (mx, 5.05), (lx + lw_, 5.05), color="#26313b", label=t["bridge_left"], label_at=(mid, 4.6), size=8.3)
    ax.text(mid, 5.55, "Bridge (RPC)", ha="center", va="center", fontsize=8.5, weight="bold", color="#26313b")

    # --- Water path ------------------------------------------------------------
    ax.text(0.45, 3.05, t["water_path"], fontsize=10, weight="bold", color=COLORS["water"][1])
    wy, wh = 1.25, 1.35
    xs = [0.4, 2.3, 4.6, 6.6, 8.95]  # the water flows right to left
    widths = [1.5, 1.9, 1.6, 1.95, 1.55]
    names = ["water_out", "cell", "pump", "valve", "water_in"]
    for x, w, name in zip(xs, widths, names):
        box(ax, x, wy, w, wh, "alarm" if name == "valve" else "water", t[name], title_size=10)
    for (x, w), nx in zip(zip(xs, widths), xs[1:]):
        arrow(ax, (nx, wy + wh / 2), (x + w, wy + wh / 2), color=COLORS["water"][1], lw=2.4)
    cell_mid = xs[1] + widths[1] / 2
    box(ax, cell_mid - 0.85, 2.85, 1.7, 0.5, "plain", t["camera"], title_size=9)
    ax.text(cell_mid, 0.95, t["light"], ha="center", va="center", fontsize=8.5, color=COLORS["water"][1])
    arrow(ax, (cell_mid, wy + wh), (cell_mid, 2.85), color="#5b6772", lw=1.2)
    arrow(ax, (cell_mid, 3.35), (cell_mid, linux_bottom), color=COLORS["linux"][1], label=t["frames"],
          label_at=(cell_mid + 0.12, 3.6), lw=1.8, ha="left")
    # The microcontroller opens and closes the valve
    valve_mid = xs[3] + widths[3] / 2
    arrow(ax, (valve_mid, linux_bottom), (valve_mid, wy + wh), color=COLORS["mcu"][1], label=t["open_close"],
          label_at=(valve_mid + 0.12, 3.25), lw=2.0, ha="left")

    pump_mid = xs[2] + widths[2] / 2
    arrow(ax, (mx + 0.15, linux_bottom), (pump_mid, wy + wh), color=COLORS["mcu"][1], label=t["to_pump"],
          label_at=((mx + 0.15 + pump_mid) / 2, 3.15), lw=2.0)

    # --- Cloud -----------------------------------------------------------------
    cx, cw = 12.0, 3.6
    ax.text(cx + 0.05, 8.05, t["cloud"], fontsize=10, weight="bold", color=COLORS["cloud"][1], va="center")
    box(ax, cx, 6.1, cw, 1.75, "cloud", t["db"], t["db_note"], title_size=10.5, body_size=8.6)
    box(ax, cx, 3.85, cw, 1.45, "cloud", t["dash"], t["dash_note"], title_size=10.5, body_size=8.6)
    box(ax, cx, 1.25, cw, 1.45, "alarm", t["tg"], t["tg_note"], title_size=10.5, body_size=8.6)
    arrow(ax, (11.0, 7.35), (cx, 7.35), color=COLORS["cloud"][1], label=t["upload"], label_at=(11.5, 6.92), size=8)
    arrow(ax, (cx + 1.3, 6.1), (cx + 1.3, 5.3), color=COLORS["cloud"][1], lw=1.4)
    arrow(ax, (cx + 2.5, 5.3), (cx + 2.5, 6.1), color=COLORS["cloud"][1], lw=1.4, ls="--")
    arrow(ax, (cx, 6.45), (11.0, 6.45), color=COLORS["cloud"][1], ls="--", label=t["reset"],
          label_at=(11.5, 5.85), size=8)
    arrow(ax, (11.0, 4.1), (cx, 2.2), color=COLORS["alarm"][1], label=t["alerts"], label_at=(11.35, 3.25), size=8.5,
          rad=-0.15)
    arrow(ax, (cx + cw - 0.25, 6.1), (cx + cw - 0.25, 2.7), color=COLORS["alarm"][1], ls=":", lw=1.4,
          label=t["silent"], label_at=(cx + cw - 0.25, 3.55), size=8)

    # --- Fail-safe line --------------------------------------------------------
    box(ax, 0.4, 0.2, 15.2, 0.55, "alarm", radius=0.1, lw=1.2)
    ax.text(8.0, 0.475, t["failsafe"], ha="center", va="center", fontsize=9.6, color=COLORS["alarm"][1],
            weight="bold")

    stem = out_dir / f"how-it-works-{lang}"
    fig.savefig(stem.with_suffix(".png"), dpi=110, facecolor="white")
    fig.savefig(stem.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    return stem


def main(argv=None):
    for lang in TEXT:
        stem = draw(lang)
        print(f"wrote {stem.name}.png and .svg")


if __name__ == "__main__":
    sys.exit(main())
