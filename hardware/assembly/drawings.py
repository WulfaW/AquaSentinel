"""Technical drawings of the integrated device and the electronics box (orthographic, dimensioned PNGs).

Called by `assembly.py --drawings`. Views are drawn straight from the assembled solids, so the
dimensions are the model's own; parts still marked placeholder/MEASURE are drawn dashed in the legend.
"""

from pathlib import Path

import numpy as np

VIEWS = {  # name: (drop axis, horizontal axis, vertical axis, sign of the depth axis towards the viewer)
    "top": (2, 0, 1, +1),
    "front": (1, 0, 2, -1),
    "side": (0, 1, 2, +1),  # from the right
}


def _project(ax, parts, view, hide=()):
    from matplotlib.collections import PolyCollection

    drop, h, v, s = VIEWS[view]
    light = np.array([-0.4, -0.5, 0.75])
    light /= np.linalg.norm(light)
    items = []
    for p in parts:
        if p.key in hide:
            continue
        m = p.solid.to_mesh()
        vert = np.asarray(m.vert_properties)[:, :3]
        tri = np.asarray(m.tri_verts)
        a, b, c = vert[tri[:, 0]], vert[tri[:, 1]], vert[tri[:, 2]]
        n = np.cross(b - a, c - a)
        nn = np.linalg.norm(n, axis=1)
        ok = nn > 1e-9
        n = n[ok] / nn[ok, None]
        facing = s * n[:, drop] > 0
        if not facing.any():
            continue
        shade = 0.55 + 0.45 * np.clip(n[facing] @ light, 0, 1)
        col = np.array(p.colour[:3])
        cols = np.clip(col[None, :] * shade[:, None], 0, 1)
        alpha = 1.0 if p.key == "enclosure_lid" else max(p.colour[3], 0.25)
        polys = np.stack([a[ok][facing], b[ok][facing], c[ok][facing]], axis=1)[:, :, [h, v]]
        depth = s * np.stack([a[ok][facing], b[ok][facing], c[ok][facing]], axis=1)[:, :, drop].mean(axis=1)
        for poly, cc, d in zip(polys, cols, depth):
            items.append((d, poly, (*cc, alpha)))
    items.sort(key=lambda t: t[0])
    ax.add_collection(PolyCollection([t[1] for t in items], facecolors=[t[2] for t in items], edgecolors="none",
                                     antialiased=False))
    ax.autoscale_view()
    ax.set_aspect("equal")


def _dim(ax, p0, p1, offset, text=None, fs=8):
    """Dimension line between p0 and p1, shifted by offset (dx, dy)."""
    p0, p1, off = np.asarray(p0, float), np.asarray(p1, float), np.asarray(offset, float)
    a, b = p0 + off, p1 + off
    for p, q in ((p0, a), (p1, b)):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="0.4", lw=0.5)
    ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "<->", "lw": 0.7, "color": "0.15"})
    d = np.linalg.norm(p1 - p0)
    mid = (a + b) / 2
    vertical = abs(b[0] - a[0]) < abs(b[1] - a[1])
    ax.text(mid[0], mid[1], text or f"{d:.0f}", fontsize=fs, ha="center", va="center", rotation=90 if vertical else 0,
            bbox={"fc": "white", "ec": "none", "pad": 0.6})


def _bounds(p):
    b = p.solid.bounding_box()
    return np.array(b[:3]), np.array(b[3:])


def draw_device(L, ep, parts, path: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    P = {p.key: p for p in parts}
    fig = plt.figure(figsize=(17, 12))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.75, 1], height_ratios=[1.15, 1])
    hide = ("cabinet",)

    ax = fig.add_subplot(gs[0, 0])
    _project(ax, parts, "top", hide)
    tlo, thi = _bounds(P["tray"])
    blo, bhi = _bounds(P["enclosure_base"])
    _dim(ax, (0, 0), (L.plate_x, 0), (0, -28), f"taban levhası {L.plate_x:.0f}")
    _dim(ax, (0, 0), (0, L.plate_y), (-28, 0), f"{L.plate_y:.0f}")
    _dim(ax, (tlo[0], tlo[1]), (thi[0], tlo[1]), (0, -12), f"tepsi {thi[0] - tlo[0]:.0f}")
    _dim(ax, (thi[0], thi[1]), (thi[0], tlo[1]), (8, 0), f"{thi[1] - tlo[1]:.0f}")
    _dim(ax, (0, L.plate_y), (tlo[0], L.plate_y), (0, 14), f"{tlo[0]:.0f}")
    _dim(ax, (thi[0], L.plate_y), (blo[0], L.plate_y), (0, 14), f"{blo[0] - thi[0]:.0f}")
    _dim(ax, (blo[0], L.plate_y), (bhi[0], L.plate_y), (0, 14), f"kutu {bhi[0] - blo[0]:.0f}")
    # M3 holes through the base plate (box ears + tray corners), marked
    o = L.box_origin(ep)
    for x, y in ep.ears:
        ax.plot(o[0] + x, o[1] + y, "+", color="red", ms=9, mew=1.2)
    ax.text(bhi[0] - 2, blo[1] - 22, "+ = M3 delik (levhada Ø3,4, altta somun)", color="red", fontsize=8, ha="right")
    hlo, hhi = _bounds(P["holder_base"])
    ax.text((tlo[0] + thi[0]) / 2, tlo[1] + 4, "ISLAK BÖLGE (tepsi içi)", ha="center", fontsize=9, color="#0b4a80",
            weight="bold")
    ax.text((blo[0] + bhi[0]) / 2, bhi[1] + 30, "KURU BÖLGE", ha="center", fontsize=9, color="#7a3e00", weight="bold")
    ax.set_title("Üstten görünüş (ışık kabini gizli), ölçüler mm", fontsize=11)
    ax.set_xlim(-45, L.plate_x + 15)
    ax.set_ylim(-45, L.plate_y + 30)

    ax = fig.add_subplot(gs[1, 0])
    _project(ax, parts, "front", ())
    clo, chi = _bounds(P["cabinet"])
    _dim(ax, (thi[0], 0), (thi[0], L.tray_h), (10, 0), f"{L.tray_h:.0f}")
    _dim(ax, (bhi[0], 0), (bhi[0], blo[2]), (10, 0), f"{blo[2]:.0f}")
    elo, ehi = _bounds(P["enclosure_lid"])
    _dim(ax, (bhi[0], 0), (bhi[0], ehi[2]), (30, 0), f"{ehi[2]:.0f}")
    _dim(ax, (clo[0], 0), (clo[0], chi[2]), (-14, 0), f"kabin {chi[2]:.0f}")
    _dim(ax, (0, -L.plate_t), (L.plate_x, -L.plate_t), (0, -16), f"{L.plate_x:.0f}")
    ax.set_title("Önden görünüş (ışık kabini yarı saydam)", fontsize=11)

    ax = fig.add_subplot(gs[1, 1])
    _project(ax, parts, "side", hide)
    hlo, hhi = _bounds(P["holder_base"])
    _dim(ax, (0, 0), (L.plate_y, 0), (0, -16), f"{L.plate_y:.0f}")
    _dim(ax, (hhi[1], 0), (hhi[1], hhi[2]), (12, 0), f"kolon {hhi[2]:.0f}")
    ax.set_title("Sağdan görünüş (y →, kabin gizli)", fontsize=11)

    ax = fig.add_subplot(gs[0, 1])
    ax.axis("off")
    lines = ["No  Parça                                         Kaynak    Durum"]
    for p in parts:
        lines.append(f"{p.no:>2}  {p.name_tr[:44]:<44}  {p.source:<8}  {p.status}")
    ax.text(0, 1, "\n".join(lines), family="DejaVu Sans Mono", fontsize=7.2, va="top")
    ax.set_title("Numaralı parça listesi (renderlardaki numaralar)", fontsize=11, loc="left")

    fig.suptitle("AquaSentinel bütünleşik cihaz, genel montaj resmi (tasarım; basılmadı, ölçülmedi)", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def draw_enclosure(ep, path: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.patches as patches
    import matplotlib.pyplot as plt

    import enclosure as E

    base, lid = E.build_base(ep), E.build_lid(ep)
    fig = plt.figure(figsize=(16, 11))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 1])

    def fill(ax, polys, colour="0.8"):
        from matplotlib.path import Path as MP
        verts, codes = [], []
        for poly in polys:
            verts += [*poly, poly[0]]
            codes += [MP.MOVETO] + [MP.LINETO] * (len(poly) - 1) + [MP.CLOSEPOLY]
        if verts:
            ax.add_patch(patches.PathPatch(MP(verts, codes), facecolor=colour, edgecolor="0.1", lw=0.6))
            ax.autoscale_view()

    w = ep.wall
    ax = fig.add_subplot(gs[0, :])
    fill(ax, base.slice(-ep.floor + 1.0).to_polygons(), "0.85")
    fill(ax, base.slice(1.0).to_polygons(), "0.6")
    _dim(ax, (-w, -w), (ep.inner_x + w, -w), (0, -24), f"{ep.outer_x:.1f}")
    _dim(ax, (ep.inner_x + w, -w), (ep.inner_x + w, ep.inner_y + w), (26, 0), f"{ep.outer_y:.1f}")
    xs = sorted({x for x, _ in ep.ears})
    _dim(ax, (xs[0], ep.ears[0][1]), (xs[1], ep.ears[0][1]), (0, -10), f"{xs[1] - xs[0]:.0f}")
    ys = sorted({y for _, y in ep.ears})
    _dim(ax, (xs[1], ys[0]), (xs[1], ys[1]), (16, 0), f"{ys[1] - ys[0]:.1f}")
    for x, y in ep.ears:
        ax.text(x, y, f"M3\n({x:.0f}; {y:.1f})", fontsize=6.5, ha="center", va="center", color="red")
    for (y, _), n in zip(ep.notches, ("pompa", "valf", "prob")):
        ax.annotate(f"{n} çentiği y={y:.0f}", xy=(-w, y), xytext=(-60, y), arrowprops={"arrowstyle": "->"},
                    va="center", fontsize=7)
    uy, uz = ep.usb_center
    ax.annotate(f"USB-C y={uy:.1f}", xy=(-w, uy), xytext=(-60, uy), arrowprops={"arrowstyle": "->"}, va="center",
                fontsize=7)
    ax.annotate(f"12 V jak x={ep.jack_x:.0f}", xy=(ep.jack_x, ep.inner_y + w), xytext=(ep.jack_x, ep.inner_y + 22),
                arrowprops={"arrowstyle": "->"}, ha="center", fontsize=7)
    ax.annotate(f"ana şalter x={ep.switch_x:.0f}", xy=(ep.switch_x, -w), xytext=(ep.switch_x + 25, -22),
                arrowprops={"arrowstyle": "->"}, ha="center", fontsize=7)
    for r, n in ((ep.board_rect, "UNO Q"), (ep.signal_board, "sinyal pertinaksı 60×40"),
                 (ep.power_board, "güç pertinaksı 50×50"), *[(r, f"MOSFET {i + 1}") for i, r in enumerate(ep.mosfet_bays)]):
        ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, f"{n}\n({r[0]:.0f}; {r[1]:.0f})", fontsize=7, ha="center",
                va="center")
    ax.set_title("Taban, plan (açık gri: taban kesiti; koyu: iç, 1 mm üstte). Koordinatlar iç köşeden, mm", fontsize=10)
    ax.set_aspect("equal")
    ax.set_xlim(-75, ep.inner_x + 40)

    ax = fig.add_subplot(gs[1, 0])
    fill(ax, base.rotate([-90, 0, 0]).slice(w / 2).to_polygons(), "0.75")
    sw, sh = ep.switch_cut
    _dim(ax, (ep.switch_x - sw / 2, ep.switch_z + sh / 2), (ep.switch_x + sw / 2, ep.switch_z + sh / 2), (0, 8))
    _dim(ax, (ep.switch_x + sw / 2, ep.switch_z - sh / 2), (ep.switch_x + sw / 2, ep.switch_z + sh / 2), (8, 0))
    _dim(ax, (-w, -ep.floor), (-w, ep.inner_h), (-10, 0), f"{ep.inner_h + ep.floor:.1f}")
    for sx in (-1, 1):
        x = ep.plate_x + sx * ep.plate_hole_dx
        ax.text(x, ep.plate_z - 6, f"M3\nx={x:.0f}", fontsize=6.5, ha="center", va="top", color="red")
    ax.set_title("Ön duvar (dıştan): şalter kesiti 30×22 (ÖLÇÜLECEK), plaka vidaları", fontsize=10)
    ax.set_aspect("equal")

    ax = fig.add_subplot(gs[1, 1])
    fill(ax, lid.slice(ep.wall_top + ep.lid_t - 0.3).to_polygons(), "0.75")
    rx, ry = ep.reset_button_xy
    ax.text(rx, ry, f"Ø{ep.reset_button_d}", fontsize=7, ha="center", va="center")
    ax.set_title(f"Kapak, üstten: reset Ø{ep.reset_button_d} ({rx:.0f}; {ry:.0f}), LED penceresi 0,6 mm", fontsize=10)
    ax.set_aspect("equal")

    fig.suptitle("Elektronik kutusu v2, teknik resim (tasarım; ÖLÇÜLECEK işaretli ölçüler doğrulanmadı)", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def draw_all(L, ep, parts, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    draw_device(L, ep, parts, out / "device_general_arrangement.png")
    draw_enclosure(ep, out / "enclosure_v2_drawing.png")
