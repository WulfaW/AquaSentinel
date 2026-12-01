"""Build the production package for the lab team: print table, parts list, filament/cost, drawings, views.

Reads the committed STL files (what will actually be printed) and the registry in parts.py. Nothing here
is a physical measurement: every number is computed from the model files.

    pip install manifold3d trimesh numpy matplotlib
    python hardware/production/build_package.py            # tables + drawings + views
    python hardware/production/build_package.py --tables   # tables only (fast)
    python hardware/production/build_package.py --check    # CI: files exist, solids are closed, tables up to date

Outputs (all in this folder): baski-tablosu.md, parts.csv, cizimler/*.png + teknik-cizimler.pdf, gorunumler/*.png.
"""

import argparse
import csv
import hashlib
import importlib.util
import io
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import parts as reg  # noqa: E402

LINE_W = 0.45  # mm, extrusion width for a 0.4 mm nozzle
FIL_AREA = math.pi * 0.875 ** 2  # mm2, 1.75 mm filament
OVERHEAD = 1.05  # skirt / brim / purge
REPRINT = 1.30  # allowance for failed or repeated prints in the budget line


# ----------------------------------------------------------------------------------------------- geometry
def load(path: Path):
    tm = trimesh.load(path, process=True)
    m = Manifold(Mesh(vert_properties=np.asarray(tm.vertices, dtype=np.float32),
                      tri_verts=np.asarray(tm.faces, dtype=np.uint32)))
    return tm, m


def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def filament(tm: trimesh.Trimesh, part: reg.Part) -> dict:
    """Slicer-like estimate: perimeter shell + sparse infill. Typically within ±20 % of a slicer."""
    vol = tm.volume  # mm3
    shell = min(vol, tm.area * part.walls * LINE_W / 2)  # area counts both faces of a thin wall
    printed = shell + (vol - shell) * part.infill / 100
    mat = part.material.split()[0]
    grams = printed / 1000 * reg.DENSITY[mat] * OVERHEAD
    return {"vol_cm3": vol / 1000, "grams": grams, "metres": printed * OVERHEAD / FIL_AREA / 1000,
            "tl": grams / 1000 * reg.TL_PER_KG}


def measure(part: reg.Part) -> dict:
    path = ROOT / next(iter(part.files.values()))
    tm, m = load(path)
    size = np.ptp(tm.bounds, axis=0)
    first = m.slice(float(tm.bounds[0][2]) + 0.1).area()
    return {"tm": tm, "m": m, "size": size, "watertight": bool(tm.is_watertight and tm.is_volume),
            "bodies": len(m.decompose()), "bed_mm2": first, "on_bed": abs(tm.bounds[0][2]) < 1e-3,
            "sha": {k: sha8(ROOT / v) for k, v in part.files.items()}, **filament(tm, part)}


def _polys(cs):
    for p in cs.to_polygons():
        p = np.asarray(p)
        if len(p) < 3:
            continue
        x, y = p[:, 0], p[:, 1]
        area = 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
        per = np.sum(np.hypot(np.diff(np.r_[x, x[0]]), np.diff(np.r_[y, y[0]])))
        yield p, area, per


def holes(m: Manifold, axis: str):
    """Round holes and hex nut traps along one axis: [(u, v, kind, size, depth_from, depth_to)] in part coords.

    u, v are the two other coordinates (x,y for 'z'; x,z for 'y'; y,z for 'x'). Size is the diameter for a
    round hole and the across-flats for a hex.
    """
    if axis == "z":
        mm = m
    elif axis == "y":
        mm = m.rotate([-90, 0, 0])  # y' = z, z' = -y
    else:
        mm = m.rotate([0, 90, 0])  # x' = z, z' = -x
    b = mm.bounding_box()
    lo, hi = b[2], b[5]
    n = int(min(400, max(20, (hi - lo) / 0.25)))
    found = {}
    for z in np.linspace(lo + 0.05, hi - 0.05, n):
        for p, area, per in _polys(mm.slice(float(z))):
            if area >= 0:
                continue
            a = -area
            circ = 4 * math.pi * a / per ** 2
            if 0.88 < circ < 0.925:
                kind, size = "altıgen", 2 * math.sqrt(a / (2 * math.sqrt(3)))  # across flats
            elif circ > 0.95:
                kind, size = "delik", 2 * math.sqrt(a / math.pi)
            else:
                continue
            if not 1.0 <= size <= 30.0:
                continue
            c = p.mean(axis=0)
            if axis == "z":
                u, v, d = c[0], c[1], z
            elif axis == "y":
                u, v, d = c[0], c[1], -z
            else:
                u, v, d = c[1], c[0], -z  # (y, z)
                u, v = c[1], c[0]
            key = (round(u, 1), round(v, 1), kind, round(size, 1))
            lo_d, hi_d = found.get(key, (d, d))
            found[key] = (min(lo_d, d), max(hi_d, d))
    return [(k[0], k[1], k[2], k[3], v[0], v[1]) for k, v in found.items()]


def audit_report() -> dict:
    """Konu 3's generated audit (hardware/audit/REPORT.md): per STL path -> (material, blocking, warnings)."""
    path = ROOT / "hardware" / "audit" / "REPORT.md"
    out = {}
    if not path.exists():
        return out
    for block in path.read_text(encoding="utf-8").split("\n### `")[1:]:
        name = "hardware/" + block.split("`", 1)[0]
        mat = block.split("Material: **", 1)[1].split("**", 1)[0] if "Material: **" in block else ""
        lines = block.splitlines()
        out[name] = (mat, [ln[2:].replace("❌ **BLOCKING:** ", "") for ln in lines if ln.startswith("- ❌")],
                     [ln[4:].strip() for ln in lines if ln.startswith("- ⚠️")])
    return out


def audit_cell(part, audit) -> str:
    rows = [audit.get(v) for v in part.files.values()]
    if not rows or any(r is None for r in rows):
        return "denetimde yok"
    b = sum(len(r[1]) for r in rows)
    w = max(len(r[2]) for r in rows)
    return (f"**{b} bloklayıcı**" if b else "0 bloklayıcı") + (f", {w} uyarı" if w else "")


# --------------------------------------------------------------------------------------------- tables
def fmt(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


def rel(path: str) -> str:
    """Link from this folder to a repo path."""
    return "../../" + path


def build_tables(measured: dict) -> tuple[str, str]:
    parts = reg.PARTS
    audit = audit_report()
    hw = {h.hid: h for h in reg.HARDWARE}
    out = io.StringIO()
    w = out.write
    w("# Baskı tablosu (otomatik)\n\n")
    w("> Bu dosya `build_package.py` tarafından `parts.py` kaydından ve depodaki STL dosyalarından üretilir; "
      "elle düzenlemeyin. Ölçüler ve gramajlar **modelden hesaplanmıştır**, hiçbir parça henüz basılıp "
      "ölçülmedi. Dilimleyicinin verdiği gramaj esastır (bu tahmin genelde ±%20).\n\n")
    w("Durumlar: " + " · ".join(f"**{v}** (`{k}`)" for k, v in reg.STATUS.items()) +
      ". Hiçbir parça \"üretime hazır\" değildir; bir parça ancak kabul kriterleri fiziksel olarak "
      "sağlandığında ve sonuç #55'e yazıldığında onaylanır.\n\n")

    w("## 1. Parça listesi ve baskı ayarları\n\n")
    w("| No | Parça | Adet | Malzeme | Baskı yönü | Katman / duvar / dolgu | Destek | Ölçü (mm) | Gram | Konu 3 denetimi | Durum |\n")
    w("|---|---|---|---|---|---|---|---|---|---|---|\n")
    for p in parts:
        if p.status == "ESKI":
            continue
        d = measured[p.pid]
        sz = " × ".join(fmt(v) for v in d["size"])
        qty = str(p.qty) if p.qty else "0 (alternatif)"
        w(f"| **{p.pid}** | {p.name} | {qty} | {p.material} | {p.orientation} | "
          f"{fmt(p.layer, 2)} / {p.walls} / %{p.infill} | {p.support} | {sz} | {fmt(d['grams'], 0)} | "
          f"{audit_cell(p, audit)} | {reg.STATUS[p.status]} |\n")

    w("\n## 2. Parça ayrıntıları\n\n")
    for p in parts:
        d = measured[p.pid]
        w(f"### {p.pid}: {p.name}\n\n")
        w(f"- **Görevi:** {p.role}\n")
        w(f"- **Revizyon:** {p.rev}. Tasarım kaynağı: [{p.owner_doc}]({rel(p.owner_doc)})\n")
        w("- **Dosya:** " + "; ".join(f"{k}: [`{Path(v).name}`]({rel(v)}) (imza `{d['sha'][k]}`)"
                                       for k, v in p.files.items()) + "\n")
        if p.status == "ESKI":
            w(f"- **Durum:** {reg.STATUS[p.status]}. {p.waits_for}\n\n")
            continue
        w(f"- **Adet:** {p.qty if p.qty else '0, yalnızca gerekirse'} · **Malzeme:** {p.material} · "
          f"**Yön:** {p.orientation}\n")
        w(f"- **Ayarlar:** katman {fmt(p.layer, 2)} mm, {p.walls} duvar, %{p.infill} dolgu, destek: {p.support}\n")
        w(f"- **Model:** {' × '.join(fmt(v) for v in d['size'])} mm, {fmt(d['vol_cm3'], 2)} cm³, "
          f"tablaya temas {fmt(d['bed_mm2'], 0)} mm², "
          f"{'kapalı tek parça' if d['watertight'] and d['bodies'] == 1 else '**KAPALI DEĞİL / ÇOK PARÇA**'}\n")
        w(f"- **Filament (tahmin):** {fmt(d['grams'], 0)} g, {fmt(d['metres'], 1)} m, ≈ {fmt(d['tl'], 0)} TL\n")
        if p.hardware:
            w("- **Montaj malzemesi:** " + ", ".join(f"{n} × {hw[h].name} ({h})" for h, n in p.hardware) + "\n")
        w(f"- **Durum:** {reg.STATUS[p.status]}" + (f". Bekleyen: {p.waits_for}" if p.waits_for else "") + "\n")
        first = audit.get(next(iter(p.files.values())))
        if first:
            w(f"- **Konu 3 denetimi** ([REPORT.md]({rel('hardware/audit/REPORT.md')})): Konu 3'ün önerdiği malzeme {first[0]} (karar: PLA, §4); "
              + ("bloklayıcı: " + "; ".join(first[1]) if first[1] else "bloklayıcı yok")
              + ("; uyarılar: " + "; ".join(first[2]) if first[2] else "") + "\n")
        w("- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):\n")
        for a in p.accept:
            w(f"  - [ ] {a}\n")
        w("\n")

    # hardware totals for one complete build (no coupons, no alternatives)
    w("## 3. Montaj malzemesi (bir tam cihaz)\n\n")
    w("Numuneler (P01–P04) aynı vida ve somunları ödünç kullanır, alternatifler (adet 0) sayılmaz. "
      "Tepsinin içinde duran parçalar (LED köşeleri, kabin ayakları, hortum klipsleri) vidalanmaz, bantlanır: "
      "tepsi delinmez. Kabin açıları bant yerine M3 ile de bağlanabilir (hardware/parts/PARCALAR.md).\n\n")
    w("| No | Malzeme | Özellik | Adet | Kullanıldığı parçalar | Kaynak | Not |\n|---|---|---|---|---|---|---|\n")
    for h in sorted(reg.HARDWARE, key=lambda h: h.hid):
        users = [(p, c) for p in parts for hid, c in p.hardware
                 if hid == h.hid and p.status != "ESKI" and p.qty and not p.group.endswith("numuneler")]
        n = sum(c * p.qty for p, c in users)
        who = ", ".join(f"{p.pid}" + (f" ×{c * p.qty}" if c * p.qty > 1 else "") for p, c in users)
        w(f"| {h.hid} | {h.name} | {h.spec} | {n if n else '-'} | {who or '-'} | {h.source} | {h.note} |\n")
    w("\n## 4. Filament ve maliyet\n\n")
    w(f"Karar (1 Ara 2026): bütün parçalar **PLA** ile basılır, elde PETG yok. Fiyat referansı BOM #16 (PETG), "
      f"{fmt(reg.TL_PER_KG, 2)} TL/kg: PLA'nın fiyatı depoda olmadığı için aynı TL/kg ile gösterildi (gerçek ek harcama yok). "
      f"Tahmine %{round((OVERHEAD - 1) * 100)} etek/brim payı dahil, dolgu ve duvar sayısı parça başına kayıtlıdır; "
      f"son satır ayrıca %{round((REPRINT - 1) * 100)} yeniden baskı payı ekler.\n\n")
    w("| Grup | Parçalar | PLA (g) | Metre | TL |\n|---|---|---|---|---|\n")
    groups = {}
    for p in parts:
        if p.status == "ESKI" or (p.qty == 0):
            continue
        groups.setdefault(p.group, []).append(p)
    tot = {"PLA": 0.0, "m": 0.0, "tl": 0.0}
    for g, ps in groups.items():
        row = {"PLA": 0.0, "m": 0.0, "tl": 0.0}
        for p in ps:
            d = measured[p.pid]
            row["PLA"] += d["grams"] * p.qty
            row["m"] += d["metres"] * p.qty
            row["tl"] += d["tl"] * p.qty
        for k in tot:
            tot[k] += row[k]
        w(f"| {g} | {', '.join(p.pid for p in ps)} | {fmt(row['PLA'], 0)} | {fmt(row['m'], 1)} | {fmt(row['tl'], 0)} |\n")
    w(f"| **Toplam** | | **{fmt(tot['PLA'], 0)}** | **{fmt(tot['m'], 1)}** | **{fmt(tot['tl'], 0)}** |\n")
    w(f"| Yeniden baskı payıyla (×{fmt(REPRINT, 2)}) | | {fmt(tot['PLA'] * REPRINT, 0)} | "
      f"{fmt(tot['m'] * REPRINT, 1)} | {fmt(tot['tl'] * REPRINT, 0)} |\n")
    alt = [p for p in parts if p.qty == 0 and p.status != "ESKI"]
    if alt:
        g = sum(measured[p.pid]["grams"] for p in alt)
        w(f"\nAlternatifler ({', '.join(p.pid for p in alt)}) basılırsa: +{fmt(g, 0)} g.\n")
    w(f"\nSonuç: bir tam cihaz yeniden baskı payıyla ≈ {fmt(tot['PLA'] * REPRINT, 0)} g PLA, tek 1 kg makaranın altında: "
      "**filament satın almak gerekmiyor**. Önce ekipteki makarada bu kadar filament kaldığını tartarak kontrol edin. "
      "PETG yalnızca PLA hücre numunesi 48 sa testinde sızdırırsa veya PLA kutu içi ısınma testinde 45 °C'yi geçerse "
      "düşünülür (Konu 3 ıslak bölge ve kutu için PETG öneriyor); o zaman da önce onay alın.\n")

    # csv
    c = io.StringIO()
    cw = csv.writer(c, lineterminator="\n")
    cw.writerow(["no", "parca", "dosya", "imza", "revizyon", "adet", "malzeme", "yon", "katman_mm", "duvar",
                 "dolgu_yuzde", "destek", "x_mm", "y_mm", "z_mm", "hacim_cm3", "gram", "metre", "tl",
                 "kapali_tek_parca", "durum", "bekleyen"])
    for p in parts:
        d0 = measured[p.pid]
        for k, v in p.files.items():
            tm = load(ROOT / v)[0]  # each variant (75x25 / 76x26) has its own envelope and weight
            d = {**d0, **filament(tm, p)}
            cw.writerow([p.pid, f"{p.name} ({k})", v, d["sha"][k], p.rev, p.qty, p.material, p.orientation,
                         p.layer, p.walls, p.infill, p.support, *[round(float(s), 2) for s in np.ptp(tm.bounds, axis=0)],
                         round(d["vol_cm3"], 2), round(d["grams"], 1), round(d["metres"], 2), round(d["tl"], 1),
                         d["watertight"] and d["bodies"] == 1, p.status, p.waits_for])
    return out.getvalue(), c.getvalue()


# ------------------------------------------------------------------------------------------- drawings
VIEW_TOP, VIEW_FRONT, VIEW_SIDE = (90, -90), (0, -90), (0, 0)  # u,v = (x,y), (x,z), (y,z)


def _dim(ax, a, b, text, horizontal):
    kw = dict(arrowprops=dict(arrowstyle="<->", lw=0.7, color="#b91c1c", shrinkA=0, shrinkB=0))
    ax.annotate("", a, b, **kw)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if horizontal:
        ax.text(*mid, text, ha="center", va="bottom", fontsize=7, color="#b91c1c")
    else:
        ax.text(*mid, text + " ", ha="right", va="center", fontsize=7, color="#b91c1c", rotation=90)


def _section(m: Manifold, y: float):
    """Polygons of the cut at plane y (coordinates x, z)."""
    cs = m.rotate([-90, 0, 0]).slice(float(-y))  # y' = z, z' = -y
    return [np.asarray(p) for p in cs.to_polygons() if len(p) >= 3]


def drawing(part: reg.Part, d: dict, path: Path, pdf=None):
    """A4 sheet: three hidden-line views in first-angle-free 'projected' layout + section A-A + iso + data."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath
    import render3d

    tm, m = d["tm"], d["m"]
    lo, hi = tm.bounds
    sx, sy, sz = d["size"]
    gap = max(12.0, 0.12 * max(sx, sy, sz))
    ppm = min(14.0, 1800 / max(sx + sy + gap, sy + 2 * sz + 2 * gap))
    fig = plt.figure(figsize=(11.69, 8.27))  # A4 landscape
    ax = fig.add_axes([0.02, 0.03, 0.64, 0.86])
    info = fig.add_axes([0.67, 0.03, 0.32, 0.86])
    info.axis("off")
    grey = [(tm, "#dfe4ea", 1.0)]
    # paper position of each view: (offset_u, offset_v) added to the projected coordinates
    places = {
        "front": (VIEW_FRONT, -lo[0], -lo[2]),
        "top": (VIEW_TOP, -lo[0], sz + gap - lo[1]),
        "side": (VIEW_SIDE, sx + gap - lo[1], -lo[2]),
    }
    for name, ((el, az), du, dv) in places.items():
        img, (u0, u1, v0, v1), _ = render3d.render(grey, el, az, px_per_mm=ppm, margin=0.0)
        ax.imshow(img, extent=(u0 + du, u1 + du, v0 + dv, v1 + dv), interpolation="bilinear", zorder=1)
    # section A-A through the middle of y, below the front view
    ymid = (lo[1] + hi[1]) / 2
    polys = _section(m, ymid)
    sec_dv = -(sz + gap)
    if polys:
        verts, codes = [], []
        for p in polys:
            q = p - [lo[0], lo[2]] + [0, sec_dv]
            verts += q.tolist() + [q[0].tolist()]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(q) - 1) + [MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(verts, codes), facecolor="#f3d9d0", edgecolor="#7f1d1d", hatch="////",
                               lw=0.6, zorder=2))
    off = 0.04 * max(sx, sy, sz) + 3
    labels = {"top": "Üstten", "front": "Önden", "side": "Yandan (sağdan)"}
    ax.text(0, sz + gap + sy + 2 * off + 2, labels["top"], fontsize=8, va="bottom")
    ax.text(0, sz + 2, labels["front"], fontsize=8, va="bottom")
    ax.text(sx + gap, sz + 2, labels["side"], fontsize=8, va="bottom")
    ax.text(0, -gap + 2, f"Kesit A-A (y = {fmt(ymid - lo[1])} mm, en küçük köşeden)", fontsize=8, va="bottom")
    # A-A cut line on the top view
    yA = sz + gap + (ymid - lo[1])
    ax.plot([-4, sx + 4], [yA, yA], ls=(0, (8, 3, 2, 3)), lw=0.6, color="#7f1d1d", zorder=3)
    ax.text(-5, yA, "A", fontsize=8, ha="right", va="center", color="#7f1d1d")
    # overall dimensions
    _dim(ax, (0, sz + gap + sy + off), (sx, sz + gap + sy + off), fmt(sx), True)
    _dim(ax, (-off, sz + gap), (-off, sz + gap + sy), fmt(sy), False)
    _dim(ax, (-off, 0), (-off, sz), fmt(sz), False)
    _dim(ax, (sx + gap, -off), (sx + gap + sy, -off), fmt(sy), True)

    found = {"z": holes(m, "z"), "y": holes(m, "y"), "x": holes(m, "x")}
    to_paper = {"z": lambda u, v: (u - lo[0], v - lo[1] + sz + gap),
                "y": lambda u, v: (u - lo[0], v - lo[2]),
                "x": lambda u, v: (u - lo[1] + sx + gap, v - lo[2])}
    origin = {"z": (lo[0], lo[1], lo[2]), "y": (lo[0], lo[2], lo[1]), "x": (lo[1], lo[2], lo[0])}
    names = {"z": ("X", "Y", "Z"), "y": ("X", "Z", "Y"), "x": ("Y", "Z", "X")}
    groups = {}
    for hk, lst in found.items():
        for u, v, kind, size, a, b in lst:
            px, py = to_paper[hk](u, v)
            ax.plot(px, py, marker="+", color="#1d4ed8", ms=7, mew=0.8, zorder=4)
            key = (hk, kind, size, round(b - a, 1))
            groups.setdefault(key, []).append((u - origin[hk][0], v - origin[hk][1], a - origin[hk][2],
                                               b - origin[hk][2], px, py))
    rows = []
    for gi, ((hk, kind, size, depth), pts) in enumerate(sorted(groups.items(), key=lambda t: (t[0][0], -t[0][2]))):
        tag = chr(ord("a") + gi) if gi < 26 else str(gi)
        for p in pts:
            ax.text(p[4] + 1.2, p[5] + 1.2, tag, fontsize=6.5, color="#1d4ed8", zorder=5)
        nu, nv, nd = names[hk]
        sym = "altıgen AF" if kind == "altıgen" else "Ø"
        where = "; ".join(f"({fmt(p[0])}, {fmt(p[1])})" for p in pts[:4]) + (" …" if len(pts) > 4 else "")
        rows.append(f"{tag}) {len(pts)}× {sym}{fmt(size)}  {nd} ekseni, {nd}={fmt(pts[0][2])}…{fmt(pts[0][3])}\n"
                    f"   {nu},{nv}: {where}")
    ax.set_aspect("equal")
    ax.set_xlim(-off - 10, sx + gap + sy + 6)
    ax.set_ylim(-(sz + gap) - 6, sz + gap + sy + 2 * off + 10)
    ax.axis("off")

    # iso picture in the info column
    img, ext, _ = render3d.render([(tm, "#4b8bbe", 1.0)], 28, -55, width_px=700)
    iso = fig.add_axes([0.70, 0.03, 0.27, 0.27])
    iso.imshow(img, extent=ext)
    iso.axis("off")

    files = "\n".join(f"  {k}: {Path(v).name} [{d['sha'][k]}]" for k, v in part.files.items())
    text = (f"{part.pid}  {part.name}\n\n"
            f"Revizyon: {part.rev}\nDosya (imza = sha256 ilk 8):\n{files}\n\n"
            f"Malzeme: {part.material}\nYön: {part.orientation}\n"
            f"Katman {fmt(part.layer, 2)} mm · {part.walls} duvar · %{part.infill}\nDestek: {part.support}\n"
            f"Dış ölçü: {fmt(sx)} × {fmt(sy)} × {fmt(sz)} mm\n"
            f"Hacim {fmt(d['vol_cm3'], 2)} cm³ · ≈ {fmt(d['grams'], 0)} g\n"
            f"Durum: {reg.STATUS[part.status]}\n\n"
            f"Delikler / somun yuvaları ({len(rows)} grup, + işaretleri)\n"
            f"konum: parçanın en küçük köşesinden, mm\n"
            + ("\n".join(rows[:12]) if rows else "  yok") + ("\n  …" if len(rows) > 12 else ""))
    info.text(0, 1, text, va="top", ha="left", fontsize=6.3, family="DejaVu Sans Mono")
    fig.suptitle(f"AquaSentinel · {part.pid} {part.name} · ölçüler mm · modelden, basılı parça ölçülmedi · "
                 "gizli kenarlar çizilmez", fontsize=10, x=0.02, ha="left")
    fig.savefig(path, dpi=110)
    if pdf is not None:
        pdf.savefig(fig)
    plt.close(fig)



# ---------------------------------------------------------------------------------------- assemblies
def _module(name, rel_path):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _tm(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def _box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    return Manifold.cube([sx, sy, sz]).translate([x - sx / 2, y - sy / 2, z])


def _screw(x, y, z_head_bottom, length):
    head = Manifold.cylinder(3.0, 2.75, 2.75, 24).translate([x, y, z_head_bottom])
    shaft = Manifold.cylinder(length, 1.5, 1.5, 16).translate([x, y, z_head_bottom - length])
    return head + shaft


def _nut(x, y, z):
    r = 5.5 / math.sqrt(3)
    return (Manifold.cylinder(2.4, r, r, 6) - Manifold.cylinder(3, 1.5, 1.5, 16).translate([0, 0, -0.3])
            ).translate([x, y, z])


COL = {"print": "#2f6f9f", "clamp": "#4b8bbe", "glass": "#a7d8f0", "seal": "#e4572e", "metal": "#8d99ae",
       "holder": "#5b8c5a", "carriage": "#7fb069", "pad": "#f2e8cf", "camera": "#333333"}


def _part(pid):
    return next(p for p in reg.PARTS if p.pid == pid)


def flow_cell_scene(explode: float):
    """Flow cell v2 (4 mm) with glass, seal, clamp, screws and nuts. explode = 0 assembled, 1 exploded."""
    fc = _module("flow_cell", "hardware/flow-cell/flow_cell.py")
    c = fc.Params(chamber_depth=4.0)
    t = c.thickness
    gx, gy = c.groove_half
    e = explode
    items = []
    _, cell = load(ROOT / _part("P05").files["lam 75×25"])
    _, clamp = load(ROOT / _part("P06").files["lam 75×25"])
    items.append(("H01", "Alt cam (yapıştırılır)", _box(c.slide_l, c.slide_w, 1.0, z=-1.0 - 10 * e), COL["glass"], 0.55))
    items.append(("P05", "Akış hücresi", cell, COL["print"], 1.0))
    mesh = None
    for side in (-1, 1):
        strip = _box(0.3, c.chamber_w + 2 * c.mesh_slot_ext - 0.4, c.chamber_depth - 0.2,
                     x=side * (c.chamber_l / 2 + c.mesh_slot_w / 2), z=0.1 + 5 * e)
        mesh = strip if mesh is None else mesh + strip
    items.append(("H07", "2 elek şeridi", mesh, COL["seal"], 1.0))
    ring = (_box(2 * gx + 0.8, 2 * gy + 0.8, 0.8) - _box(2 * gx - 0.8, 2 * gy - 0.8, 1.0, z=-0.1))
    items.append(("H06", "Conta", ring.translate([0, 0, c.chamber_depth - 0.5 + 10 * e]), "#c0392b", 1.0))
    items.append(("H01", "Üst cam (sökülebilir)", _box(c.slide_l, c.slide_w, 1.0, z=c.chamber_depth + 18 * e),
                  COL["glass"], 0.55))
    items.append(("P06", "Kelepçe", clamp.translate([0, 0, t + 28 * e]), COL["clamp"], 1.0))
    screws = nuts = None
    for x, y in fc.ear_positions(c):
        s = _screw(x, y, t + c.clamp_t + 42 * e, 8.0)
        n = _nut(x, y, 0.1 - 14 * e)
        screws = s if screws is None else screws + s
        nuts = n if nuts is None else nuts + n
    items.append(("H02", "4 × M3 × 8", screws, COL["metal"], 1.0))
    items.append(("H03", "4 × M3 somun", nuts, COL["metal"], 1.0))
    return items


def camera_scene(explode: float, distance=70.0):
    ch = _module("camera_holder", "hardware/camera-holder/camera_holder.py")
    p = ch.Params()
    c = p.cell()
    e = explode
    _, base = load(ROOT / _part("P09").files["lam 75×25"])
    _, carriage = load(ROOT / _part("P10").files["lam 75×25"])
    _, cell = load(ROOT / _part("P05").files["lam 75×25"])
    _, clamp = load(ROOT / _part("P06").files["lam 75×25"])
    lift = 45 * e
    z_car = p.object_z + distance + 60 * e
    items = [
        ("H11", "LED panel (yer tutucu)", _box(230, 170, 8, y=10, z=-8 - 15 * e), COL["pad"], 0.9),
        ("P09", "Tutucu tabanı", base, COL["holder"], 1.0),
        ("H01", "Alt cam", _box(c.slide_l, c.slide_w, p.glass_t, z=p.base_t + lift), COL["glass"], 0.55),
        ("P05", "Akış hücresi", cell.translate([0, 0, p.cell_z0 + lift]), COL["print"], 1.0),
        ("P06", "Kelepçe", clamp.translate([0, 0, p.cell_z0 + c.thickness + lift * 1.3]), COL["clamp"], 1.0),
        ("P10", "Kamera kızağı", carriage.translate([0, 0, z_car]), COL["carriage"], 1.0),
        ("--", "Kamera (seçilmedi, #51)", _box(40, 27, 12, z=z_car + p.arm_t + 2 + 20 * e), COL["camera"], 0.35),
    ]
    return items, p


def render(items, path: Path, views, title, balloons=True, size=(12, 8), notes=(), label=None):
    """Rendered views of a scene; the last view gets numbered balloons (parts-list numbers)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import render3d
    meshes = [(pid, name, _tm(m) if isinstance(m, Manifold) else m, col, a) for pid, name, m, col, a in items]
    bounds = np.vstack([t.bounds for _, _, t, _, _ in meshes])
    corners = np.array(np.meshgrid(*[[bounds[:, i].min(), bounds[:, i].max()] for i in range(3)])).reshape(3, -1).T
    fig = plt.figure(figsize=size)
    n = len(views)
    cols = min(n, 2)
    rows = math.ceil(n / cols)
    for k, (vt, elev, azim) in enumerate(views):
        ax = fig.add_subplot(rows, cols, k + 1)
        img, ext, to_mm = render3d.render([(t, col, a) for _, _, t, col, a in meshes], elev, azim,
                                          width_px=1400 if n == 1 else 800, bounds=corners)
        ax.imshow(img, extent=ext, interpolation="bilinear")
        ax.set_title(vt, fontsize=10)
        ax.axis("off")
        if balloons and k == n - 1:
            seen, anchors = set(), []
            for pid, name, t, col, a in meshes:
                if (pid, name) in seen or (label is not None and name not in label):
                    continue
                seen.add((pid, name))
                uv = to_mm(t.vertices)
                vc = (uv[:, 1].min() + uv[:, 1].max()) / 2
                score = uv[:, 0] - 0.6 * np.abs(uv[:, 1] - vc)  # right-hand edge, near mid-height
                p = uv[np.argmax(score)]
                anchors.append((p, f"{pid}  {name}"))
            span_u, span_v = ext[1] - ext[0], ext[3] - ext[2]
            two = len(anchors) > 12
            mid = (ext[0] + ext[1]) / 2
            sides = ([a for a in anchors if a[0][0] < mid], [a for a in anchors if a[0][0] >= mid]) if two \
                else ([], anchors)
            for side, group in zip((-1, 1), sides):
                group.sort(key=lambda q: -q[0][1])
                x_lab = ext[0] - 0.03 * span_u if side < 0 else ext[1] + 0.03 * span_u
                ys = np.linspace(ext[3] - 0.05 * span_v, ext[2] + 0.05 * span_v, max(len(group), 1))
                for (p, text), y in zip(group, ys):
                    ax.annotate(text, xy=p, xytext=(x_lab, y), fontsize=8, va="center",
                                ha="right" if side < 0 else "left",
                                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#555", lw=0.6),
                                arrowprops=dict(arrowstyle="-", lw=0.6, color="#555"))
            if two:
                ax.set_xlim(ext[0] - 0.42 * span_u, ext[1] + 0.42 * span_u)
                continue
            ax.set_xlim(ext[0], ext[1] + 0.45 * (ext[1] - ext[0]))
    fig.suptitle(title, fontsize=12)
    for i, t in enumerate(notes):
        fig.text(0.01, 0.01 + 0.022 * i, t, fontsize=8, color="#444")
    fig.tight_layout(rect=(0, 0.02 + 0.022 * len(notes), 1, 0.96))
    fig.savefig(path, dpi=110)
    plt.close(fig)



ISO = ("İzometrik", 28, -55)
TOP = ("Üstten", 90, -90)
FRONT = ("Önden", 0, -90)
SIDE = ("Yandan", 0, 0)


def build_views(out: Path):
    out.mkdir(exist_ok=True)
    note = "modelden çizildi; basılmadı, monte edilmedi"
    render(flow_cell_scene(0), out / "hucre-montajli.png", [TOP, FRONT, SIDE, ISO],
           f"Akış hücresi v2 alt montajı ({note})", balloons=False)
    render(flow_cell_scene(1), out / "hucre-patlatilmis.png", [("Patlatılmış görünüm", 22, -60)],
           f"Akış hücresi v2: patlatılmış ({note})", size=(12, 7.5))
    items, p = camera_scene(0)
    render(items, out / "istasyon-montajli.png", [TOP, FRONT, SIDE, ISO],
           f"Görüntüleme istasyonu: LED panel + tutucu + hücre + kamera kızağı, plaka 70 mm ({note})",
           balloons=False, size=(12, 10))
    items = device_scene(0)
    render(items, out / "cihaz-montajli.png", [TOP, FRONT, SIDE, ISO],
           f"Bütünleşik cihaz, ışık kabini kaldırılmış ({note}; pompa, valf, kaplar, tepsi, LED panel yer tutucu)",
           balloons=False, size=(14, 10))
    render(device_scene(1), out / "cihaz-patlatilmis.png", [("Patlatılmış görünüm", 24, -58)],
           f"Bütünleşik cihaz: patlatılmış, parça numaraları baskı tablosuyla aynı ({note})", size=(15, 10))
    items, _ = camera_scene(1)
    render(items, out / "istasyon-patlatilmis.png", [("Patlatılmış görünüm", 20, -60)],
           f"Görüntüleme istasyonu: patlatılmış ({note})", size=(12, 9))


DEVICE_LABEL = {  # hardware/assembly key -> (number in this package, label)
    "base_plate": ("--", "Taban levhası (hazır, 740 × 400 kesim)"), "tray": ("--", "Sızıntı tepsisi (hazır, ölçülecek)"),
    "electronics": ("--", "Elektronik (zarf)"), "led_pad": ("H11", "LED panel (yer tutucu)"),
    "camera": ("--", "ESP32-CAM (zarf)"), "slides": ("H01", "Lamlar"), "pump": ("--", "Pompa (zarf)"),
    "valve": ("--", "Valf (zarf, seçilmedi)"), "sample": ("--", "Numune kabı (yer tutucu)"),
    "waste": ("--", "Atık kabı (yer tutucu)"), "probe": ("--", "DS18B20 prob"), "tubing": ("H08", "Hortumlar"),
    "cables": ("--", "Kablolar"),
}


def device_scene(explode: float, cabinet=False):
    """Konu 2's integrated device (hardware/assembly) labelled with this package's part numbers."""
    sys.path.insert(0, str(ROOT / "hardware" / "assembly"))
    asm = _module("assembly", "hardware/assembly/assembly.py")
    _, _, parts, _, _ = asm.build()
    by_file = {}
    for p in reg.PARTS:
        for v in p.files.values():
            by_file.setdefault(v, (p.pid, p.name))
    items = []
    for q in parts:
        if q.key == "cabinet" and not cabinet:
            continue
        pid, name = by_file.get(q.file) or DEVICE_LABEL.get(q.key, ("--", q.name_tr))
        if q.key == "cabinet":
            pid, name = "--", "Işık kabini (hazır levha)"
        rgba = q.colour
        alpha = 0.35 if q.key in ("cabinet",) else (0.55 if q.key in ("slides",) else 1.0)
        m = q.solid.translate([v * explode for v in q.explode])
        items.append((pid, name, m, "#%02x%02x%02x" % tuple(int(255 * c) for c in rgba[:3]), alpha))
    return items


HILITE = "#f59e0b"
STEPS = [  # (file, title, scene, names shown, names added in this step)
    ("adim-01", "1. Alt camı hücreye yapıştırın (akvaryum silikonu, 24 sa kürlenme)", "cell",
     ["Akış hücresi", "Alt cam (yapıştırılır)"], ["Alt cam (yapıştırılır)"]),
    ("adim-02", "2. Elek şeritlerini iki yarığa yerleştirin, uçlarını silikonla sabitleyin", "cell",
     ["Akış hücresi", "Alt cam (yapıştırılır)", "2 elek şeridi"], ["2 elek şeridi"]),
    ("adim-03", "3. Dört M3 somunu alttan altıgen yuvalara bastırın", "cell",
     ["Akış hücresi", "Alt cam (yapıştırılır)", "2 elek şeridi", "4 × M3 somun"], ["4 × M3 somun"]),
    ("adim-04", "4. Contayı oluğa yerleştirin (0,8 mm kordon ya da kürlenmiş silikon boncuk)", "cell",
     ["Akış hücresi", "Alt cam (yapıştırılır)", "2 elek şeridi", "4 × M3 somun", "Conta"], ["Conta"]),
    ("adim-05", "5. Üst camı cebe oturtun (cebin tabanına değmeli)", "cell",
     ["Akış hücresi", "Alt cam (yapıştırılır)", "2 elek şeridi", "4 × M3 somun", "Conta",
      "Üst cam (sökülebilir)"], ["Üst cam (sökülebilir)"]),
    ("adim-06", "6. Kelepçeyi koyun, 4 × M3 × 8 vidayı çapraz sırayla hafifçe sıkın", "cell",
     None, ["Kelepçe", "4 × M3 × 8"]),
    ("adim-07", "7. Tutucu tabanını LED panelin ortasına koyun (iki şerit çift taraflı bant)", "station",
     ["LED panel (yer tutucu)", "Tutucu tabanı"], ["Tutucu tabanı"]),
    ("adim-08", "8. Hücreyi durdurucuların arasına bırakın; giriş (alçak diken) numune tarafında", "station",
     ["LED panel (yer tutucu)", "Tutucu tabanı", "Alt cam", "Akış hücresi", "Kelepçe"],
     ["Alt cam", "Akış hücresi", "Kelepçe"]),
    ("adim-09", "9. Kızağı kolona geçirin, ölçekten yüksekliği okuyup M3 vidayla kilitleyin", "station",
     ["LED panel (yer tutucu)", "Tutucu tabanı", "Alt cam", "Akış hücresi", "Kelepçe", "Kamera kızağı"],
     ["Kamera kızağı"]),
    ("adim-10", "10. Kamerayı plakaya bağlayın (adaptör kamera seçilince), kalibrasyon", "station",
     None, ["Kamera (seçilmedi, #51)"]),
]


def build_steps(out: Path):
    scenes = {"cell": flow_cell_scene(0), "station": camera_scene(0)[0]}
    for fname, title, sc, shown, new in STEPS:
        items = []
        for pid, name, m, col, a in scenes[sc]:
            if shown is not None and name not in shown:
                continue
            items.append((pid, name, m, HILITE if name in new else col, a if a < 1 or name not in new else 1.0))
        view = [("", 26, -58)] if sc == "cell" else [("", 22, -58)]
        render(items, out / f"{fname}.png", view, title, size=(9, 5.2) if sc == "cell" else (9, 8),
               notes=["Turuncu: bu adımda eklenen. Modelden çizildi, gerçek montaj fotoğrafı değil."], label=new)


# -------------------------------------------------------------------------------------------- main
def unregistered():
    known = {v for p in reg.PARTS for v in p.files.values()}
    return sorted(f.relative_to(ROOT).as_posix() for f in (ROOT / "hardware").rglob("*.stl")
                  if f.relative_to(ROOT).as_posix() not in known
                  and "FINAL_PRINT_PACKAGE" not in f.parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if a file is missing, open, or the tables are stale")
    ap.add_argument("--tables", action="store_true", help="only write the tables")
    ap.add_argument("--final", action="store_true", help="also write FINAL_PRINT_PACKAGE/ and its zip (after a full build)")
    args = ap.parse_args()

    problems = []
    for p in reg.PARTS:
        for v in p.files.values():
            if not (ROOT / v).exists():
                problems.append(f"{p.pid}: missing {v}")
    if problems:
        sys.exit("\n".join(problems))
    measured = {p.pid: measure(p) for p in reg.PARTS}
    for p in reg.PARTS:
        d = measured[p.pid]
        if p.status != "ESKI" and not (d["watertight"] and d["bodies"] == 1):
            problems.append(f"{p.pid}: not one closed solid")
    md, cs = build_tables(measured)
    extra = unregistered()
    if extra:
        print("STL files not in parts.py (add them):\n  " + "\n  ".join(extra))

    if args.check:
        stale = [n for n, txt in (("baski-tablosu.md", md), ("parts.csv", cs))
                 if not (HERE / n).exists() or (HERE / n).read_text(encoding="utf-8") != txt]
        if stale:
            problems.append("stale, run build_package.py --tables: " + ", ".join(stale))
        import final_package
        problems += final_package.check(reg)
        if problems:
            sys.exit("\n".join(problems))
        print(f"production package OK: {len(reg.PARTS)} parts, tables and final package up to date")
        return
    if problems:
        sys.exit("\n".join(problems))

    (HERE / "baski-tablosu.md").write_text(md, encoding="utf-8")
    (HERE / "parts.csv").write_text(cs, encoding="utf-8")
    print("baski-tablosu.md, parts.csv")
    if args.tables:
        if args.final:
            import final_package
            print(f"FINAL_PRINT_PACKAGE: {final_package.build(reg, measured)} STL")
        return

    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.backends.backend_pdf import PdfPages
    dd = HERE / "cizimler"
    dd.mkdir(exist_ok=True)
    with PdfPages(HERE / "teknik-cizimler.pdf", metadata={"Title": "AquaSentinel teknik çizimler"}) as pdf:
        for p in reg.PARTS:
            if p.status == "ESKI":
                continue
            drawing(p, measured[p.pid], dd / f"{p.pid}.png", pdf)
            print(f"cizimler/{p.pid}.png")
    build_views(HERE / "gorunumler")
    build_steps(HERE / "gorunumler")
    print("gorunumler/*.png")
    if args.final:
        import final_package
        print(f"FINAL_PRINT_PACKAGE: {final_package.build(reg, measured)} STL")


if __name__ == "__main__":
    main()
