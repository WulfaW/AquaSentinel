"""scripts/build_submission.py: the competition files, named as the participant guide asks."""

import re
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import build_submission as bs  # noqa: E402


def test_team_name_becomes_a_safe_prefix():
    assert bs.slug("Su Bekçileri") == "su_bekcileri"
    assert bs.slug("ÇİĞDEM & Öğün 2026!") == "cigdem_ogun_2026"
    with pytest.raises(SystemExit):
        bs.slug("!!!")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    media = tmp_path_factory.mktemp("media")
    image = np.full((60, 80, 3), 128, np.uint8)
    for name in ("kapak.png", "proje.jpg", "akis_hucresi.jpg", "kablolama.png"):
        cv2.imencode(Path(name).suffix, image)[1].tofile(str(media / name))
    (media / "video.mp4").write_bytes(b"not really a video")
    out = tmp_path_factory.mktemp("dist")
    return bs.build("Su Bekçileri", "Ad Soyad, Ad Soyad", media, "https://projecthub.arduino.cc/x/aquasentinel",
                    contact={"[Ad Soyad]": "Dorukhan"}, out=out), out


def test_robotistan_package_follows_the_naming_rules(built):
    result, out = built
    names = sorted(p.name for p in result["folder"].iterdir())
    assert all(re.fullmatch(r"su_bekcileri_[a-z0-9_]+\.[a-z0-9]+", n) for n in names), names
    for required in ("kapak.jpg", "proje.jpg", "video.mp4", "blog.docx", "kod.zip", "app_lab.zip",
                     "devre_semasi.pdf", "devre_semasi.jpg", "bom.xlsx", "3d_model.stl"):
        assert f"su_bekcileri_{required}" in names, required
    assert {"su_bekcileri_foto_01.jpg", "su_bekcileri_foto_02.jpg"} <= set(names)
    with zipfile.ZipFile(result["package"]) as z:
        assert result["package"].name == "su_bekcileri_proje_dosyalari.zip"
        assert all(n.startswith("su_bekcileri_proje_dosyalari/") for n in z.namelist())
    assert result["missing"] == []


def test_email_is_filled_in(built):
    _, out = built
    text = (out / "eposta.txt").read_text(encoding="utf-8")
    assert text.startswith("Konu: Arduino UNO Q Yarışması – Su Bekçileri Takımı – AquaSentinel Projesi")
    assert "Takım Adı: Su Bekçileri" in text and "Takım Üyeleri: Ad Soyad, Ad Soyad" in text
    assert "Arduino Project Hub Proje Linki: https://projecthub.arduino.cc/x/aquasentinel" in text
    assert "su_bekcileri_proje_dosyalari.zip" in text and "**" not in text


def test_app_zip_is_clean_and_complete(built):
    result, _ = built
    with zipfile.ZipFile(result["hub"] / "aquasentinel_app_v1.zip") as z:
        names = z.namelist()
    assert {"aquasentinel/app.yaml", "aquasentinel/python/main.py", "aquasentinel/sketch/sketch.ino",
            "aquasentinel/sketch/safety.h"} <= set(names)
    assert not any("/data/" in n or "/tests/" in n or "__pycache__" in n for n in names)


def test_blog_and_bom_are_turkish_documents(built):
    import docx
    import openpyxl

    result, _ = built
    blog = docx.Document(str(result["folder"] / "su_bekcileri_blog.docx"))
    headings = [p.text for p in blog.paragraphs if p.style.name.startswith("Heading")]
    assert headings[:3] == ["1. Problem ve ihtiyaç", "2. Çözüm fikri", "3. Çalışma prensibi"]
    assert len(blog.inline_shapes) >= 4  # the write-up's images are embedded
    assert not any(p.text.startswith("Kılavuzun") for p in blog.paragraphs)  # draft notes left out
    bom = openpyxl.load_workbook(str(result["folder"] / "su_bekcileri_bom.xlsx"))
    sheet = bom["Robotistan"]
    assert [c.value for c in sheet[1]][:5] == ["#", "Parça", "Adet", "Ürün", "Birim TL"]
    links = [c.hyperlink.target for row in sheet.iter_rows(min_row=2) for c in row if c.hyperlink]
    assert links and all(u.startswith("https://www.robotistan.com/") for u in links)
    assert any(isinstance(c.value, float) for c in sheet["E"][1:])  # prices stay numbers


def test_missing_media_is_listed(tmp_path):
    result = bs.build("Test", out=tmp_path / "dist")
    assert len(result["missing"]) == 4
    report = (tmp_path / "dist" / "EKSIKLER.txt").read_text(encoding="utf-8")
    assert "test_kapak.jpg" in report and "test_video.mp4" in report and "[YAPILACAK" in report


def test_secrets_never_go_into_a_zip(tmp_path):
    z = tmp_path / "x.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("aquasentinel/app/data/config.json", "{}")
    with pytest.raises(SystemExit, match="never be shared"):
        bs.check_zip(z)
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("aquasentinel/dashboard/.env.example", "X=")
    bs.check_zip(z)  # the placeholder template is fine
