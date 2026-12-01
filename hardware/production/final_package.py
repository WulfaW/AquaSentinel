"""Kerem'in nihai baskı paketi: FINAL_PRINT_PACKAGE/ (build_package.py --final yazar, --check doğrular).

Her şey parts.py kaydından ve mevcut dosyalardan kopyalanır; yeni tasarım yok. Klasör Kerem'e olduğu gibi
(zip) verilebilsin diye depodan bağımsız okunur: depo içi bağlantılar düz metne çevrilir.
"""

import csv
import hashlib
import io
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "FINAL_PRINT_PACKAGE"
ZIP = HERE / "AquaSentinel_FINAL_PRINT_PACKAGE"  # + .zip (gitignored)

STAGES = [
    ("01_PRINT_NOW", "Şimdi bas: 4 numune",
     "Lamı ölçün, doğru `lam_*` klasörünü seçin, 4 numuneyi birer adet basıp kabul ölçütlerini işaretleyin. "
     "Hiçbiri geçmeden 02'ye geçmeyin."),
    ("02_PRINT_AFTER_COUPON_TESTS", "Numuneler geçince bas",
     "Önce 4 mm hücre + 3 mm kelepçe (P05 + P06), sonra kamera tutucu (basılmış hücre ölçülünce). "
     "`Baskıya hazır (deneme)` olanlar birer adet deneme olarak basılır ama her satırın `Önce yapılacak` "
     "sütununu okuyun (bazıları sonradan bir ölçüme bağlıdır). `alternatif_yalnizca_gerekirse` klasörü yalnızca "
     "belirtilen sorunda."),
    ("03_PRINT_AFTER_MEASUREMENTS", "Ölçüm sonrası bas",
     "Gerçek parçanın ölçüsü alınmadan basmayın. Gereken ölçüler her satırda; değerleri 07'deki forma yazın, "
     "dosya yeni ölçüyle yeniden üretilir."),
]


def _stage(p):
    if p.status == "OLCUM":
        return STAGES[2][0]
    if p.status == "DENEME" and p.group.endswith("numuneler"):
        return STAGES[0][0]
    return STAGES[1][0]


def _targets(reg):
    """(relative path in package, source path, part) for every printable STL (superseded v1 excluded)."""
    out = []
    for p in reg.PARTS:
        if p.status == "ESKI":
            continue
        for label, src in p.files.items():
            sub = _stage(p)
            if p.qty == 0:
                sub += "/alternatif_yalnizca_gerekirse"
            if label.startswith("lam "):
                sub += "/lam_" + label.split()[1].replace("×", "x")
            out.append((f"{sub}/{p.pid}_{Path(src).name}", ROOT / src, p))
    return out


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _plain_links(text):
    """Repo-relative links break outside the repo: keep the text and name the repo path."""
    return re.sub(r"\[([^\]]+)\]\((\.\./[^)#]*)(#[^)]*)?\)", lambda m: f"{m[1]} (depoda: {m[2].lstrip('./')})", text)


def _liste(reg, parts, measured, title, intro):
    o = [f"# {title}\n\n{intro}\n\n",
         "| No | Parça | Adet | Dosya | Durum | Yön, katman / duvar / dolgu, destek | ~g | Önce yapılacak / ölçülecek |\n"
         "|---|---|---|---|---|---|---|---|\n"]
    for p in parts:
        files = ", ".join(f"`{Path(v).name}` ({k})" if k != "tümü" else f"`{Path(v).name}`" for k, v in p.files.items())
        o.append(f"| **{p.pid}** | {p.name} | {p.qty if p.qty else '0 (alternatif)'} | {files} | {reg.STATUS[p.status]} | "
                 f"{p.orientation}; {p.layer} mm / {p.walls} / %{p.infill}; destek: {p.support} | "
                 f"{measured[p.pid]['grams']:.0f} | {p.waits_for or '-'} |\n")
    o.append("\nKabul ölçütleri ve vida/somun: [`baski-tablosu.md`](../04_ASSEMBLY_GUIDE/baski-tablosu.md). "
             "Hepsi **PLA**; suya değen parçalar doğal/düz renk, %100 dolgu (kurallar paket README'sinde).\n")
    return "".join(o)


def _form(reg, parts_by_key):
    data = json.loads((ROOT / "hardware/parts/interfaces.json").read_text(encoding="utf-8"))
    rows = [("Lam", "Lamın uzunluğu × genişliği × kalınlığı (mm)", "kumpas", "75 × 25 × 1,0–1,2 (varsayım)",
             "P01–P10 (dosya seti seçimi)", ""),
            ("T1", "Tepsi: iç en × boy × yükseklik ve dış en × boy", "kumpas / şerit metre", "iç 470 × 350 × 45 (yer tutucu)",
             "P15, tüm cihaz yerleşimi", ""),
            ("T2", "Taban levhası kalınlığı (vida boyları 5 mm'ye göre seçildi: M3 × 25 kutu, M3 × 12 köşe tutucu)",
             "kumpas", "5", "P11, P14, P15", ""),
            ("K1", "Basılmış P05 hücrenin çerçeve dış ölçüsü, kulaklar hariç (±0,3 mm içinde mi)", "kumpas",
             "81,4 × 31,4 (76×26: 82,4 × 32,4)", "P09, P10", ""),
            ("E-a", "D4184 MOSFET modülü dış ölçüsü", "kumpas", "≤ 42 × 21", "P11", ""),
            ("E-b", "KCD4 şalter: panel kesiti ve gövde derinliği", "kumpas", "30 × 22 kesit, 28 derin", "P11", ""),
            ("E-c", "12 V jak gövdesi: Ø ve terminalli boy", "kumpas", "Ø11, 34", "P11", ""),
            ("E-d", "Reset butonu: somunla panel altı derinliği", "kumpas", "25", "P11", ""),
            ("E-e", "Kablo dış çapları (pompa, valf, DS18B20)", "kumpas", "≤ 6", "P11, P12", ""),
            ("E-f", "UNO Q 1:1 kâğıt çıktısı: USB-C ve LED matris konumu hizalı mı (evet/hayır)", "kâğıt çıktı",
             "Arduino çiziminden", "P11, P12", "")]
    needs = {}  # measurement -> parts that wait for it (interfaces.json 'needs'), besides 'used_by'
    for key, q in data["parts"].items():
        for mid in q["needs"]:
            needs.setdefault(mid, set()).add(parts_by_key.get(key, key))
    for mid, m in data["measurements"].items():
        who = ", ".join(sorted({parts_by_key.get(k, k) for k in m["used_by"]} | needs.get(mid, set())))
        rows.append((mid, m["what"], m["tool"], f"{m['default']} ({m['kind']})", who, ""))
    buf = io.StringIO()
    csv.writer(buf).writerows([("No", "Ölçülecek", "Araç", "Şimdi varsayılan", "Bekleyen parçalar", "Ölçülen değer")] + rows)
    md = ["# Ölçüm formu (Kerem / WulfaW)\n\n",
          "Tek form. Değerleri mm olarak, kumpasla, bir ondalık basamakla yazın; mümkünse parçanın fotoğrafını "
          "kumpasla birlikte çekin. Aynı tablo CSV olarak `OLCUM_FORMU.csv` içinde (Excel/Sheets).\n\n",
          "## A. Ölçümler\n\n| No | Ölçülecek | Araç | Şimdi varsayılan | Bekleyen parçalar | Ölçülen değer |\n"
          "|---|---|---|---|---|---|\n"]
    md += [f"| {a} | {b} | {c} | {d} | {e} |  |\n" for a, b, c, d, e, _ in rows]
    md.append("\nElektronik ölçümler (E1–E10: adaptör, güç, MOSFET modülleri) ayrı rehberdedir: depoda "
              "`docs/ekip/09-elektronik-montaj.md`; sonuçları Issue #11'e yazın.\n\n## B. Numune sonuçları (P01–P04)\n\n")
    for p in reg.PARTS:
        if _stage(p) == STAGES[0][0]:
            md.append(f"**{p.pid} {p.name}** (basıldı mı? tarih / sonuç: ______)\n\n" + "".join(f"- [ ] {a}\n" for a in p.accept) + "\n")
    md.append("## C. Her numune için gönderin\n\n- Fotoğraf (üstten ve yandan, yanında kumpas) \n"
              "- Kullanılan filament markası/rengi, nozul, katman, sıcaklık\n- Sonuç → Issue #55\n")
    return "".join(md), buf.getvalue()


def build(reg, measured):
    if OUT.exists():
        shutil.rmtree(OUT)
    for rel, src, _ in _targets(reg):
        (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, OUT / rel)
    live = [p for p in reg.PARTS if p.status != "ESKI"]
    for sid, title, intro in STAGES:
        ps = [p for p in live if _stage(p) == sid]
        (OUT / sid / "LISTE.md").write_text(_liste(reg, ps, measured, title, intro), encoding="utf-8")

    # 04 montaj, 05 çizimler, 06 cihaz modeli, 07 ölçüm formu: var olan dosyalar
    d4 = OUT / "04_ASSEMBLY_GUIDE"
    for n in ("montaj-rehberi.md", "numune-duzeltme.md", "baski-tablosu.md"):
        d4.mkdir(parents=True, exist_ok=True)
        (d4 / n).write_text(_plain_links((HERE / n).read_text(encoding="utf-8")), encoding="utf-8")
    shutil.copytree(HERE / "gorunumler", d4 / "gorunumler")
    shutil.copyfile(HERE / "parts.csv", d4 / "parts.csv")
    d5 = OUT / "05_TECHNICAL_DRAWINGS"
    shutil.copytree(HERE / "cizimler", d5 / "cizimler")
    shutil.copyfile(HERE / "teknik-cizimler.pdf", d5 / "teknik-cizimler.pdf")
    shutil.copytree(ROOT / "hardware/assembly/drawings", d5 / "cihaz")
    d6 = OUT / "06_FULL_DEVICE_MODEL"
    d6.mkdir()
    for n in ("aquasentinel_assembly.glb", "aquasentinel_exploded.glb", "parts.json"):
        shutil.copyfile(ROOT / "hardware/assembly" / n, d6 / n)
    shutil.copytree(ROOT / "hardware/assembly/renders", d6 / "renders")
    (d6 / "README.md").write_text(
        "# Tam cihaz modeli\n\n`aquasentinel_assembly.glb` (monte) ve `aquasentinel_exploded.glb` (patlatılmış): "
        "Windows 3B Görüntüleyici, Blender veya https://gltf-viewer.donmccurdy.com ile açılır. `renders/` hazır "
        "görünümler. Pompa, valf, kaplar, LED panel ve ESP32-CAM gövdeleri **ölçülmemiş yer tutucu** zarflardır "
        "(07'deki ölçümler alınınca model güncellenir). Model simülasyondur, fiziksel doğrulama değildir.\n",
        encoding="utf-8")
    d7 = OUT / "07_MEASUREMENT_FORM"
    d7.mkdir()
    keys = {Path(v).stem: p.pid for p in reg.PARTS for v in p.files.values()}
    md, cs = _form(reg, keys)
    (d7 / "OLCUM_FORMU.md").write_text(md, encoding="utf-8")
    (d7 / "OLCUM_FORMU.csv").write_text(cs, encoding="utf-8-sig")

    n_stl = len(_targets(reg))
    (OUT / "README.md").write_text(
        "# AquaSentinel nihai baskı paketi\n\n"
        f"**{n_stl} STL dosyası** (lam seçenekleri dahil), hepsi **PLA**. **Hiçbir parça henüz basılıp denenmedi**; "
        "boyutlar ve gramajlar STL'lerden hesaplandı, fiziksel ölçüm değildir.\n\n"
        "| Klasör | İçerik |\n|---|---|\n"
        "| `01_PRINT_NOW` | Şimdi bas: 4 numune (P01–P04). Lam 75×25 mi 76×26 mı ölçüp `lam_*` klasörünü seçin |\n"
        "| `02_PRINT_AFTER_COUPON_TESTS` | Numuneler geçince: 4 mm hücre + 3 mm kelepçe, kamera tutucu, deneme parçaları |\n"
        "| `03_PRINT_AFTER_MEASUREMENTS` | **Ölçüm bekleyenler**: gereken ölçüler `LISTE.md`'de, formu 07'ye doldurun |\n"
        "| `04_ASSEMBLY_GUIDE` | Montaj rehberi (10 adım), numune düzeltme, baskı tablosu (vida/somun dahil) |\n"
        "| `05_TECHNICAL_DRAWINGS` | Parça başına teknik çizim (PDF + PNG), cihaz genel düzeni |\n"
        "| `06_FULL_DEVICE_MODEL` | Tam cihaz 3B modeli (GLB), patlatılmış model, renderlar |\n"
        "| `07_MEASUREMENT_FORM` | Tek ölçüm formu (MD + CSV) ve numune sonuç listesi |\n\n"
        "## Baskı kuralları (suyla temas eden parçalar)\n\n"
        "- Doğal veya düz renk **PLA** (silk, metal/ahşap katkılı değil); %100 dolgu, 4 duvar, 0,2 mm katman, tabla 60 °C. "
        "Her parçanın kendi ayarı `LISTE.md`'de.\n"
        "- Sıcak su kullanmayın (PLA ~55–60 °C'de yumuşar). Silikon yüzeyleri 400 kum zımpara + izopropil.\n"
        "- Islak parçalar ve silikon için 48 saat bekletme testi zorunlu.\n"
        "- Numune sonuçlarını Issue #55'e, ölçüleri 07'deki forma yazın. PETG yalnızca PLA hücre sızdırırsa (önce onay alın).\n"
        "- Tepsi içindeki parçalar (LED köşe, kabin ayakları, hortum klipsleri) vidalanmaz, çift taraflı bantla sabitlenir.\n",
        encoding="utf-8")
    shutil.make_archive(str(ZIP), "zip", OUT.parent, OUT.name)
    return n_stl


def check(reg):
    """Every STL in the package equals its source; nothing extra, nothing missing."""
    if not OUT.exists():
        return ["FINAL_PRINT_PACKAGE yok: build_package.py --final çalıştırın"]
    want = {rel: src for rel, src, _ in _targets(reg)}
    have = {p.relative_to(OUT).as_posix() for p in OUT.rglob("*.stl")}
    bad = [f"eksik: {r}" for r in sorted(set(want) - have)] + [f"fazla: {r}" for r in sorted(have - set(want))]
    bad += [f"eski: {r}" for r, s in want.items() if r in have and _sha(OUT / r) != _sha(s)]
    return bad
