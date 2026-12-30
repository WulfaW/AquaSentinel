"""Build every file the competition asks for, named the way the guide wants them.

    python scripts/build_submission.py --team "Takım Adı" --members "Ad Soyad, Ad Soyad, Ad Soyad" \
        --media path/to/photos_and_video --hub-url https://projecthub.arduino.cc/...

Output in dist/ (git-ignored):

  dist/projecthub/                      for Arduino Project Hub
    aquasentinel_app_v1.zip               "ADD ARDUINO APP (.ZIP)": app/ without data, tests, caches
    aquasentinel_wiring_v1.pdf, aquasentinel_kicad_v1.zip, aquasentinel_bom_v1.xlsx,
    aquasentinel_flow_cell_v1.stl, aquasentinel_enclosure_{base,lid}_v1.stl     "Downloadable files"
  dist/<takim>_proje_dosyalari.zip      for maker.robotistan.com (participant guide, step 9):
    <takim>_kapak.jpg, _proje.jpg, _foto_NN.jpg, _video.mp4     from --media (team photos/video)
    <takim>_devre_semasi.pdf/.jpg, _bom.xlsx, _3d_model*.stl, _app_lab.zip, _kod.zip
    <takim>_blog.docx                     the Turkish write-up (docs/project-hub/maker-robotistan-tr.md)
  dist/eposta.txt                       the e-mail (subject + text) with the team's details filled in
  dist/EKSIKLER.txt                     what is still missing: media files, [YAPILACAK] placeholders

--media folder: kapak.* (cover), proje.* (finished project), video.* and any other photos
(build steps, wiring, ...), which become _foto_01.jpg, _foto_02.jpg, ... in name order.
Names inside the ZIP follow the guide: team prefix, lowercase, no Turkish characters or spaces.
"""

import argparse
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
WRITEUP_TR = ROOT / "docs" / "project-hub" / "maker-robotistan-tr.md"
BOM = ROOT / "hardware" / "bom.md"
KICAD = ROOT / "hardware" / "wiring" / "kicad"
STLS = {  # file in the repo -> name part
    ROOT / "hardware" / "flow-cell" / "stl" / "v2" / "flow_cell_v2_d4.stl": ("flow_cell", "3d_model"),
    ROOT / "hardware" / "flow-cell" / "stl" / "v2" / "clamp_d4.stl": ("flow_cell_clamp", "3d_model_kelepce"),
    ROOT / "hardware" / "enclosure" / "stl" / "enclosure_base.stl": ("enclosure_base", "3d_model_kutu_alt"),
    ROOT / "hardware" / "enclosure" / "stl" / "enclosure_lid.stl": ("enclosure_lid", "3d_model_kutu_kapak"),
}
APP_SKIP = {"data", "tests", "__pycache__", ".pytest_cache"}
# .env.example is the placeholder template, the only .env file that belongs in the repo.
NEVER_SHIP = re.compile(r"(^|/)(\.env(?!\.example$)[^/]*|config\.json|[^/]*device-key[^/]*|outbox\.db|telegram\.json)$")
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi", ".mkv"}
TR = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")


def say(text):
    print(f"[build] {text}", flush=True)


def slug(name):
    """'Su Bekçileri' -> 'su_bekcileri' (the guide: no Turkish characters, capitals or spaces)."""
    s = re.sub(r"[^a-z0-9]+", "_", name.translate(TR).lower()).strip("_")
    if not s:
        raise SystemExit(f"team name {name!r} has no usable letters")
    return s


# --- zips --------------------------------------------------------------------

def zip_folder(src, out, top, skip=APP_SKIP):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(src.rglob("*")):
            rel = path.relative_to(src)
            if path.is_dir() or skip & set(rel.parts) or path.suffix == ".pyc":
                continue
            z.write(path, f"{top}/{rel.as_posix()}")
    return out


def git_archive(out):
    """The committed code (git archive of HEAD): exactly what is on GitHub, nothing local."""
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
    if dirty.strip():
        say("warning: uncommitted changes are NOT in the code ZIP (it is built from the last commit)")
    subprocess.run(["git", "archive", "--format=zip", "--prefix=aquasentinel/", "-o", str(out), "HEAD"],
                   cwd=ROOT, check=True)
    return out


def check_zip(path):
    with zipfile.ZipFile(path) as z:
        bad = [n for n in z.namelist() if NEVER_SHIP.search(n)]
    if bad:
        raise SystemExit(f"{path.name} contains files that must never be shared: {bad}")


# --- BOM -> xlsx -------------------------------------------------------------

LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def md_cell(text):
    """(plain text, first link or None) from a markdown table cell."""
    link = LINK.search(text)
    plain = LINK.sub(r"\1", text)
    plain = re.sub(r"\*\*|__|\*|`", "", plain).replace("<br>", "\n").strip()
    return plain, (link.group(2) if link else None)


def md_tables(text):
    """[(section title, header, rows)] for every table under a '## ' heading."""
    tables, section, current = [], "", None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if current is None:
                current = (section, cells, [])
                tables.append(current)
            elif not all(set(c) <= set("-: ") for c in cells):
                current[2].append(cells)
        else:
            current = None
    return tables


# maker.robotistan.com texts must be Turkish (participant guide, step 9).
SHEETS_TR = {"From Robotistan": "Robotistan", "From other suppliers": "Diger tedarikciler", "Still to buy": "Alinacaklar", "Fallback": "Yedek"}
HEADERS_TR = {"Item": "Parça", "Qty": "Adet", "Product": "Ürün", "Unit TL": "Birim TL", "Purpose": "Amaç",
              "Status": "Durum", "Required spec": "Gerekli özellik", "Product / spec": "Ürün / özellik"}


def build_bom(out):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    wb = Workbook()
    wb.remove(wb.active)
    text = BOM.read_text(encoding="utf-8")
    for section, header, rows in md_tables(text):
        name = next((tr for en, tr in SHEETS_TR.items() if section.startswith(en)), section)
        ws = wb.create_sheet(re.sub(r"[\[\]:*?/\\]", "", name)[:31] or "BOM")
        ws.append([HEADERS_TR.get(md_cell(h)[0], md_cell(h)[0]) for h in header])
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for row in rows:
            values, links = zip(*(md_cell(c) for c in row))
            values = [float(v) if re.fullmatch(r"\d+(\.\d+)?", v) else v for v in values]
            ws.append(values)
            for col, url in enumerate(links, 1):
                if url and url.startswith("http"):
                    cell = ws.cell(ws.max_row, col)
                    cell.hyperlink, cell.font = url, Font(color="0563C1", underline="single")
        for col in ws.columns:
            width = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(width, 6) + 2, 60)
            for c in col:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    notes = [line.strip("* ") for line in text.splitlines() if "subtotal" in line.lower() or "toplam" in line.lower()]
    if notes:
        ws = wb.create_sheet("Notlar")
        for line in notes + [f"Kaynak: hardware/bom.md ({BOM.stat().st_size} bayt)"]:
            ws.append([md_cell(line)[0]])
    wb.save(out)
    return out


# --- Turkish write-up -> docx -----------------------------------------------

INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def add_inline(paragraph, text):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            paragraph.add_run(part[1:-1]).font.name = "Consolas"
        elif LINK.fullmatch(part):
            label, url = LINK.fullmatch(part).groups()
            paragraph.add_run(f"{label} ({url})" if url.startswith("http") else label)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


def write_docx(markdown, base, out, title):
    from docx import Document
    from docx.shared import Cm

    doc = Document()
    doc.add_heading(title, 0)
    table = None
    for raw in markdown.splitlines():
        line = raw.rstrip()
        if line.startswith("|"):
            cells = [md_cell(c)[0] for c in line.strip().strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if table is None:
                table = doc.add_table(rows=0, cols=len(cells))
                table.style = "Table Grid"
            row = table.add_row().cells
            for i, c in enumerate(cells[:len(row)]):
                row[i].text = c
            continue
        table = None
        image = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if image:
            path = (base / image.group(2)).resolve()
            if path.exists():
                doc.add_picture(str(path), width=Cm(15))
                doc.add_paragraph(image.group(1)).italic = True
            continue
        if not line.strip() or line.strip() == "---":
            continue
        if line.startswith("### "):
            doc.add_heading(line[4:], 1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], 1)
        elif re.match(r"^\s{2,}- ", line):
            add_inline(doc.add_paragraph(style="List Bullet 2"), line.strip()[2:])
        elif line.startswith("- "):
            add_inline(doc.add_paragraph(style="List Bullet"), line[2:])
        elif re.match(r"^\d+\. ", line):
            add_inline(doc.add_paragraph(style="List Number"), re.sub(r"^\d+\. ", "", line))
        elif line.startswith(">"):
            continue  # notes to ourselves in the draft, not part of the article
        else:
            add_inline(doc.add_paragraph(), line)
    doc.save(out)
    return out


def section(markdown, start, end=None):
    """Text from the '## start' heading up to the next '## ' heading (or `end`)."""
    lines = markdown.splitlines()
    i = next(n for n, line in enumerate(lines) if line.startswith("## ") and line[3:].startswith(start))
    j = next((n for n in range(i + 1, len(lines)) if lines[n].startswith("## ")), len(lines))
    return "\n".join(lines[i + 1:j])


def email(markdown, team, members, hub_url, contact):
    """Subject and body from the write-up's e-mail section, with the team's details filled in."""
    text = section(markdown, "E-posta")
    subject = re.search(r"\*\*Konu:\*\* `([^`]+)`", text).group(1)
    body = "\n".join(line[2:] if line.startswith("> ") else line[1:] if line == ">" else ""
                     for line in text.splitlines() if line.startswith(">"))
    fills = {"[Takım Adı]": team, "[YAPILACAK: Takım Adı]": team, "[takimadi]": slug(team)}
    if members:
        fills["[YAPILACAK: Ad Soyad], [YAPILACAK: Ad Soyad], [YAPILACAK: Ad Soyad]"] = members
    if hub_url:
        fills["[YAPILACAK: https://projecthub.arduino.cc/…]"] = hub_url
    for key, value in contact.items():
        if value:
            fills[key] = value
    for old, new in fills.items():
        subject, body = subject.replace(old, new), body.replace(old, new)
    body = re.sub(r"\*\*([^*]+)\*\*", r"\1", body).replace("*", "")
    return f"Konu: {subject}\n\n{body.strip()}\n"


# --- images (OpenCV's own file functions fail on non-ASCII paths on Windows) -----

def read_image(path):
    import cv2
    import numpy as np
    image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"cannot read image {path}")
    return image


def save_jpg(image, path, quality=92):
    import cv2
    ok, data = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise SystemExit(f"cannot write {path}")
    data.tofile(str(path))


# --- media -------------------------------------------------------------------

def add_media(media, out_dir, prefix):
    """Team photos and video, renamed; returns the list of what's missing."""
    missing, photos = [], []
    files = sorted(p for p in media.iterdir() if p.is_file()) if media and media.exists() else []
    by_stem = {p.stem.lower(): p for p in files}
    for role in ("kapak", "proje"):
        src = by_stem.get(role)
        if src and src.suffix.lower() in IMAGE_EXT:
            save_jpg(read_image(src), out_dir / f"{prefix}_{role}.jpg")
        else:
            missing.append(f"{prefix}_{role}.jpg  ({'kapak görseli' if role == 'kapak' else 'çalışan cihazın fotoğrafı'})")
    video = by_stem.get("video")
    if video and video.suffix.lower() in VIDEO_EXT:
        shutil.copyfile(video, out_dir / f"{prefix}_video{video.suffix.lower()}")
        if video.suffix.lower() != ".mp4":
            missing.append(f"{prefix}_video.mp4  (video {video.suffix} olarak eklendi; kılavuz .mp4 öneriyor)")
    else:
        missing.append(f"{prefix}_video.mp4  (demo videosu)")
    for p in files:
        if p.suffix.lower() in IMAGE_EXT and p.stem.lower() not in ("kapak", "proje"):
            photos.append(p)
    for n, src in enumerate(photos, 1):
        save_jpg(read_image(src), out_dir / f"{prefix}_foto_{n:02d}.jpg", 90)
    if not photos:
        missing.append(f"{prefix}_foto_NN.jpg  (yapım aşamaları, kablolama, akış hücresi fotoğrafları)")
    return missing


# --- main ----------------------------------------------------------------------

def build(team, members="", media=None, hub_url="", version=1, contact=None, out=DIST):
    prefix = slug(team)
    v = f"v{version}"
    if out.exists():
        shutil.rmtree(out)
    hub = out / "projecthub"
    folder = out / f"{prefix}_proje_dosyalari"
    hub.mkdir(parents=True)
    folder.mkdir()
    markdown = WRITEUP_TR.read_text(encoding="utf-8")

    # Project Hub
    app_zip = zip_folder(ROOT / "app", hub / f"aquasentinel_app_{v}.zip", "aquasentinel")
    shutil.copyfile(KICAD / "aquasentinel.pdf", hub / f"aquasentinel_wiring_{v}.pdf")
    zip_folder(KICAD, hub / f"aquasentinel_kicad_{v}.zip", "aquasentinel_kicad", skip={"__pycache__"})
    bom = build_bom(hub / f"aquasentinel_bom_{v}.xlsx")
    for src, (hub_name, _) in STLS.items():
        shutil.copyfile(src, hub / f"aquasentinel_{hub_name}_{v}.stl")

    # maker.robotistan.com
    shutil.copyfile(app_zip, folder / f"{prefix}_app_lab.zip")
    git_archive(folder / f"{prefix}_kod.zip")
    shutil.copyfile(KICAD / "aquasentinel.pdf", folder / f"{prefix}_devre_semasi.pdf")
    save_jpg(read_image(KICAD / "aquasentinel.png"), folder / f"{prefix}_devre_semasi.jpg", 95)
    shutil.copyfile(bom, folder / f"{prefix}_bom.xlsx")
    for src, (_, tr_name) in STLS.items():
        shutil.copyfile(src, folder / f"{prefix}_{tr_name}.stl")
    blog = section(markdown, "Detaylı proje açıklaması")
    write_docx(blog, WRITEUP_TR.parent, folder / f"{prefix}_blog.docx", f"AquaSentinel – {team} Takımı")
    missing = add_media(media, folder, prefix)

    bad = [p.name for p in folder.iterdir() if not re.fullmatch(rf"{prefix}_[a-z0-9_]+\.[a-z0-9]+", p.name)]
    if bad:
        raise SystemExit(f"names not following the guide: {bad}")
    for z in list(folder.glob("*.zip")) + list(hub.glob("*.zip")):
        check_zip(z)
    package = shutil.make_archive(str(out / f"{prefix}_proje_dosyalari"), "zip", out, folder.name)

    (out / "eposta.txt").write_text(email(markdown, team, members, hub_url, contact or {}), encoding="utf-8")
    todo = sorted(set(re.findall(r"\[YAPILACAK[^\]]*\]", markdown)))
    report = ["Eksik dosyalar (--media klasörüne ekleyin):"] + [f"  - {m}" for m in missing]
    report += ["", f"Yazıda doldurulacak yerler ({len(todo)}): docs/project-hub/maker-robotistan-tr.md"]
    report += [f"  - {t}" for t in todo]
    (out / "EKSIKLER.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    return {"package": Path(package), "folder": folder, "hub": hub, "missing": missing, "todo": todo}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--team", default="takimadi", help='team name as written, e.g. "Su Bekçileri"')
    p.add_argument("--members", default="", help='"Ad Soyad, Ad Soyad, Ad Soyad"')
    p.add_argument("--media", type=Path, help="folder with kapak.*, proje.*, video.* and other photos")
    p.add_argument("--hub-url", default="", help="the published Arduino Project Hub link")
    p.add_argument("--contact-name", default="")
    p.add_argument("--contact-email", default="")
    p.add_argument("--contact-phone", default="")
    p.add_argument("--version", type=int, default=1)
    args = p.parse_args(argv)
    if args.team == "takimadi":
        say("no --team given: files are named takimadi_... as a placeholder")
    contact = {"[Ad Soyad]": args.contact_name, "E-posta: [YAPILACAK]": args.contact_email and f"E-posta: {args.contact_email}",
               "Telefon: [YAPILACAK]": args.contact_phone and f"Telefon: {args.contact_phone}"}
    result = build(args.team, args.members, args.media, args.hub_url, args.version, contact)
    size = result["package"].stat().st_size / 1e6
    say(f"Robotistan: {result['package'].relative_to(ROOT)} ({size:.1f} MB, {len(list(result['folder'].iterdir()))} files)")
    say(f"Project Hub: {result['hub'].relative_to(ROOT)}/ ({len(list(result['hub'].iterdir()))} files)")
    say(f"e-mail text: dist/eposta.txt. Still missing: {len(result['missing'])} media files, "
        f"{len(result['todo'])} [YAPILACAK] in the write-up (dist/EKSIKLER.txt)")
    if size > 25:
        say("note: over 25 MB, too big for most e-mail attachments; share it as a Drive link instead")


if __name__ == "__main__":
    sys.exit(main())
