"""Production registry: every printed part and every piece of hardware, in one place.

This is the single source for the print table, the numbered parts list, the filament/cost estimate and the
balloons on the assembly pictures (build_package.py reads it). Add a new STL here, not in the Markdown.

Status rules (never mark a part "production ready" before its physical test):
  DENEME   print now as a test (coupons, or a part whose only unknowns are tested by printing it)
  NUMUNE   print only after the listed coupons pass and the listed measurement is written down
  OLCUM    needs a real part measured first (camera board, MOSFET module, valve...); do not print yet
  ESKI     superseded file kept for history; do not print
"""

from dataclasses import dataclass, field

STATUS = {
    "DENEME": "Baskıya hazır (deneme)",
    "NUMUNE": "Numuneler geçince",
    "OLCUM": "Ölçüm bekliyor",
    "ESKI": "Basılmaz (eski)",
}

import json as _json
import re as _re
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]

# Reference price: BOM row 16 (Fibromast PETG 1 kg, Robotistan, 27 Nov 2026). The team's PLA was already
# bought; its price is not in the repo, so the same TL/kg is used as a reference for PLA too.
TL_PER_KG = 743.79
DENSITY = {"PLA": 1.24, "PETG": 1.27}  # g/cm3, typical datasheet values


@dataclass
class Hardware:
    hid: str
    name: str
    spec: str
    source: str  # BOM row or "elde"
    note: str = ""


@dataclass
class Part:
    pid: str
    name: str
    group: str
    files: dict  # variant label -> STL path (first one is measured for the tables)
    rev: str
    role: str
    qty: int  # 0 = optional alternative, not in the totals
    material: str
    orientation: str
    layer: float
    walls: int
    infill: int  # percent
    support: str
    hardware: list = field(default_factory=list)  # (hid, count per part)
    accept: list = field(default_factory=list)
    status: str = "NUMUNE"
    waits_for: str = ""  # what has to happen before the status can move on
    owner_doc: str = ""  # where the design and its own checks live


HARDWARE = [
    Hardware("H01", "Cam lam", "75 × 25 veya 76 × 26 mm, 1,0–1,2 mm kalın", "BOM #27",
             "Kumpasla ölçün: dosya seti buna göre seçilir (mekanik-denetim 2.1)"),
    Hardware("H02", "M3 × 8 vida", "ISO 4762 / DIN 912 imbus veya DIN 7985 yıldız, paslanmaz tercih", "BOM #21"),
    Hardware("H03", "M3 somun", "ISO 4032 / DIN 934, 5,5 mm anahtar ağzı, 2,4 mm", "BOM #21",
             "Altıgen yuvalar 5,9 mm"),
    Hardware("H04", "M3 × 10 vida", "ISO 4762 / DIN 7985", "BOM #21"),
    Hardware("H05", "M3 × 6–8 vida", "UNO Q'yu 8 mm ayaklara bağlar (2,6 mm delik, sac vidası da olur)", "BOM #21"),
    Hardware("H06", "Silikon conta", "0,8 mm silikon kordon **veya** kürlenmiş akvaryum silikonu boncuğu", "BOM #25",
             "1 mm kordon kullanmayın (%50 ezilme)"),
    Hardware("H07", "Elek (mesh)", "Naylon veya paslanmaz, ~200 µm göz", "BOM #26", "Hücre başına 2 şerit, 17,7 × 4,0 mm (4 mm hücre)"),
    Hardware("H08", "Silikon hortum", "Gıdaya uygun, 3 mm iç × 5 mm dış", "BOM #23"),
    Hardware("H09", "Akvaryum silikonu", "%100 silikon, küf önleyici katkısız", "BOM #25",
             "Alt camı yapıştırma; tam kürlenmeden Daphnia ile temas yok"),
    Hardware("H10", "Çift taraflı bant", "Köpüksüz ince bant", "elde",
             "Breadboard ve MOSFET modülleri, tutucu tabanı LED panele"),
    Hardware("H12", "M3 × 12 vida", "Tepsi köşe tutucusu (P15: 3 mm flanş + 5 mm levha + somun için 10 mm yetmez); tablet durdurucu (yalnızca tablet seçeneği)", "BOM #21"),
    Hardware("H13", "M3 × 25 vida", "Kutu kulağı → ayak → taban levhası", "BOM #21",
             "4 mm kulak + 12 mm ayak + 5 mm levha + pul + somun ≈ 24 mm: M3 × 20 yetmez (Konu 4 denetimi)"),
    Hardware("H14", "M3 pul", "M3 × 25'lerin altında, levhanın altında somunla", "BOM #21"),
    Hardware("H15", "Kablo bağı", "≤ 4 mm genişlik", "elde",
             "Pompa motoru, valf, ESP32-CAM kartı, kutudaki jak"),
    Hardware("H16", "Kauçuk ped", "Ø10 × 3 mm kauçuk ayak veya EVA (ölçü M05)", "elde / kesilecek",
             "Pompa titreşim izolasyonu ve kaymaz ayaklar"),
    Hardware("H17", "M5 plastik hortum bağlantısı + O-ring", "3 mm hortum ucu, PP/PE (pirinç değil)", "yok, onaylı alım",
             "Yalnızca alternatif hücre (P42/P43) seçilirse"),
    Hardware("H18", "Aydınger / yağlı kâğıt", "1–2 kat", "elde", "Difüzör"),
    Hardware("H11", "LED panel", "A5 USB ışık masası (kendi USB adaptöründe)", "BOM #22",
             "Dış ölçüsü bilinmiyor: görsellerde yer tutucu"),
]

_FC = "hardware/flow-cell/stl/v2/"
_FC76 = "hardware/flow-cell/stl/v2/slide_76x26/"
_CH = "hardware/camera-holder/stl/"
_EN = "hardware/enclosure/stl/"

_LAM = "Lam ölçüldü (H01) ve doğru dosya seti seçildi"
_COUPONS = "P01–P04 numuneleri geçti (#55)"

PARTS = [
    # ---- 1. Test coupons: print these first, they are cheap and answer the open questions ----
    Part("P01", "Çerçeve uyum numunesi", "Akış hücresi v2: numuneler",
         {"lam 75×25": _FC + "coupon_frame_fit.stl", "lam 76×26": _FC76 + "coupon_frame_fit.stl"},
         "v2, 1 Ara 2026 (somun yuvası düzeltmesi)",
         "Lam cebi, conta oluğu ve kulak deliklerinin hizası; delik/oluk kanalları yok",
         1, "PLA", "Dosyadaki gibi, cep yukarıda", 0.2, 4, 100, "Yok",
         [("H01", 1)],
         ["Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3 (76×26: 82,4 × 32,4)",
          "Lam elle zorlamadan girer, kenarlarda ≤ 0,5 mm boşluk",
          "Conta oluğu baştan sona açık, tabanı düz",
          "4 adet Ø3,4 delikten M3 vida geçer; delik aralıkları kumpasla dosyadakiyle aynı (P06 ile hizalama P06 basılınca doğrulanır)",
          "Cep derinliği ve lam kalınlığı kumpasla yazıldı: conta seçimi buna göre (Konu 3 tahmini: tolerans "
          "yığınının 81 kombinasyonundan 6'sında ezilme < %10, yani sızıntı riski; bkz. numune-duzeltme.md)"],
         "DENEME", _LAM, "hardware/flow-cell/README.md"),
    Part("P02", "Kulak (somun) numunesi", "Akış hücresi v2: numuneler",
         {"tümü": _FC + "coupon_ear.stl"}, "v2, 30 Kas 2026",
         "M3 somun yuvası ve vida deliği", 1, "PLA", "Dosyadaki gibi, somun yuvası tablada", 0.2, 4, 100, "Yok",
         [("H02", 1), ("H03", 1)],
         ["Somun yuvaya parmakla veya hafif bastırarak girer, döndürünce dönmez",
          "M3 × 8 vida elle sonuna kadar dişler"],
         "DENEME", "", "hardware/flow-cell/README.md"),
    Part("P03", "Elek yarığı numunesi", "Akış hücresi v2: numuneler",
         {"tümü": _FC + "coupon_mesh_slot.stl"}, "v2, 30 Kas 2026 (tabanlı)",
         "0,8 mm elek yarığının basılabildiğini gösterir", 1, "PLA", "Dosyadaki gibi", 0.2, 4, 100, "Yok",
         [("H07", 1)],
         ["Yarık 4 mm derinlik boyunca açık (ışığa tutunca görünür)",
          "Elek şeridi yarığa kürdanla girer", "Taban tek parça, iki yarım ayrılmıyor"],
         "DENEME", "", "hardware/flow-cell/README.md"),
    Part("P04", "Hortum dikeni numunesi", "Akış hücresi v2: numuneler",
         {"tümü": _FC + "coupon_barb.stl"}, "v2, 30 Kas 2026",
         "En riskli detay: 0,7 mm duvarlı, havada başlayan diken", 1, "PLA", "Dosyadaki gibi", 0.2, 4, 100,
         "Önce desteksiz; sarkarsa yalnızca diken altına destek (z boşluğu 0,2)",
         [("H08", 1)],
         ["Ø1,6 delik baştan sona açık (0,8 mm tel geçer)",
          "3×5 hortum ≥ 5 mm itilerek takılır, hafif çekmede çıkmaz",
          "Hortum takılıyken 10 kez hafif bükme: çatlak yok"],
         "DENEME", "", "docs/mekanik-denetim.md"),

    # ---- 2. Flow cell: only after the coupons pass ----
    Part("P05", "Akış hücresi v2, 4 mm", "Akış hücresi v2",
         {"lam 75×25": _FC + "flow_cell_v2_d4.stl", "lam 76×26": _FC76 + "flow_cell_v2_d4.stl"},
         "v2, 30 Kas 2026",
         "Daphnia'nın izlendiği 40 × 15 × 4 mm hazne; alt cam yapıştırılı, üst cam sökülebilir",
         1, "PLA", "Dosyadaki gibi (düz alt yüz tablada)", 0.2, 4, 100,
         "Diken altı P04 sonucuna göre (Konu 3: z = 0,3 mm'de 4 havada katman uyarısı); başka yerde yok",
         [("H01", 2), ("H06", 1), ("H07", 2), ("H09", 1), ("H08", 1)],
         ["Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3; 76×26 setinde 82,4 × 32,4 (P09 tabanı buna göre)",
          "Kuru delik testi: şırıngayla dolu, çıkış kapalı, 1 dk: cep tabanı, oluk dibi, diken çevresi kuru",
          "Sızdırmazlık: üst cam + kelepçe ile 10 dk akış, kâğıt havlu kuru",
          "Dik tutup doldurunca (çıkış yukarıda) haznede kabarcık kalmıyor",
          "48 sa statik sızıntı (#56) ve 48 sa Daphnia güvenlik testi (rehber 04)"],
         "NUMUNE", _LAM + "; " + _COUPONS, "hardware/flow-cell/README.md"),
    Part("P06", "Kelepçe, 4 mm hücre için", "Akış hücresi v2",
         {"lam 75×25": _FC + "clamp_d4.stl", "lam 76×26": _FC76 + "clamp_d4.stl"}, "v2, 30 Kas 2026",
         "Üst camı contaya bastıran pencereli plaka (3 mm)", 1, "PLA", "Dosyadaki gibi, düz", 0.2, 4, 100, "Yok",
         [("H02", 4), ("H03", 4)],
         ["Delikler P05 kulaklarıyla hizalı",
          "Önce bu 3 mm kelepçe basılır (Konu 3 tahmini: 2 mm kelepçeden ~%40 az esner; ölçüm değil)", "Vidalar sıkılınca plaka çerçeve kenarına oturur, cama baskı yok",
          "48 sa sonunda vidalar hâlâ sıkı (PLA sünmesi)"],
         "NUMUNE", _COUPONS, "hardware/flow-cell/README.md"),
    Part("P07", "Akış hücresi v2, 5 mm (alternatif)", "Akış hücresi v2",
         {"lam 75×25": _FC + "flow_cell_v2_d5.stl", "lam 76×26": _FC76 + "flow_cell_v2_d5.stl"},
         "v2, 30 Kas 2026",
         "Kabarcık sorunu olursa: çıkış deliği daha yüksek", 0, "PLA", "Dosyadaki gibi", 0.2, 4, 100,
         "Diken altı P04 sonucuna göre (Konu 3: z = 0,3 mm'de 4 havada katman uyarısı); başka yerde yok",
         [("H01", 2), ("H06", 1), ("H07", 2), ("H09", 1)],
         ["P05 ile aynı"], "NUMUNE", _COUPONS + "; yalnızca 4 mm hücrede kabarcık kalırsa",
         "hardware/flow-cell/README.md"),
    Part("P08", "Kelepçe, 5 mm hücre için (alternatif)", "Akış hücresi v2",
         {"lam 75×25": _FC + "clamp_d5.stl", "lam 76×26": _FC76 + "clamp_d5.stl"}, "v2, 30 Kas 2026",
         "2 mm plaka; Konu 3 tahmini 0,04–0,22 mm esneme (kordon kuvveti varsayımlı); esnerse 4 mm hücreye dönün", 0, "PLA", "Dosyadaki gibi, düz", 0.2, 4, 100, "Yok",
         [("H02", 4), ("H03", 4)],
         ["P06 ile aynı; ayrıca pencere ortasında esneme yok"], "NUMUNE", "P07 basılırsa",
         "hardware/flow-cell/README.md"),

    # ---- 3. Camera holder: after the printed cell is measured ----
    Part("P09", "Kamera tutucu tabanı + kolon", "Kamera tutucu",
         {"lam 75×25": _CH + "holder_base.stl", "lam 76×26": _CH + "slide_76x26/holder_base.stl"},
         "1 Ara 2026 (durdurucu 4 mm, Konu 3 bulgusu #1 düzeltildi)", "Hücreyi LED panel üstünde 6 durdurucuyla konumlar; mm ölçekli kolon", 1, "PLA",
         "Dosyadaki gibi, kolon yukarı (192 mm)", 0.2, 4, 25, "Yok; 5 mm brim",
         [("H10", 1)],
         ["Hücre durdurucuların arasına zorlamadan girer ve dik çıkar (≤ 0,3 mm boşluk)",
          "Kolon dik, ölçek çizgileri okunur", "Işık penceresi haznenin tamamının altında"],
         "NUMUNE", "Basılmış P05 ölçüldü (±0,3 mm)", "hardware/camera-holder/README.md"),
    Part("P10", "Kamera kızağı + kol + plaka", "Kamera tutucu",
         {"lam 75×25": _CH + "holder_carriage.stl", "lam 76×26": _CH + "slide_76x26/holder_carriage.stl"}, "1 Ara 2026",
         "Kolonda kayar, M3 vidayla kilitlenir; evrensel kamera plakası (M3 ızgara, Ø22 pencere)", 1, "PLA",
         "Dosyadaki gibi (kol tablada)", 0.2, 4, 25, "Yok",
         [("H02", 1), ("H03", 1)],
         ["Kolonda boşluksuz kayar; vida sıkılınca hafif itmede kaymaz",
          "Kamera penceresi hazne ortasında (görüntüde ±2 mm)"],
         "NUMUNE", "P09 ile birlikte; kamera adaptörü kamera seçilince (#51)", "hardware/camera-holder/README.md"),

    # ---- 4. Electronics enclosure: real boards measured first ----
    Part("P11", "Elektronik kutusu tabanı v2", "Elektronik kutusu",
         {"tümü": _EN + "enclosure_base.stl"}, "v2, 1 Ara 2026 (Konu 2)",
         "UNO Q, 3 × MOSFET modülü, 2 pertinaks, KCD4 şalter, 12 V jak, reset butonu, buzzer; kulaklardan ayaklarla levhaya",
         1, "PLA", "Dosyadaki gibi, taban tablada", 0.2, 3, 20,
         "Yok (şalter deliği üstü 22 mm köprü)",
         [("H05", 4), ("H13", 4), ("H03", 4), ("H14", 4), ("H15", 4), ("H10", 1)],
         ["Kart 4 ayağa zorlamadan vidalanır, USB-C kesiti fişle hizalı",
          "Şalter kesite oturup tutar; jak fişi dışarıdan girer, jak kablo bağıyla sabit",
          "Kutu ayakları üstünde düz durur, tabanı levhadan ≥ 10 mm yukarıda",
          "PLA basıldıysa: 1 sa çalışmadan sonra kutu içi < 45 °C (PLA ~55 °C'de yumuşar)"],
         "OLCUM", "MOSFET modülü, KCD4 şalter kesiti/derinliği, jak gövdesi, reset butonu derinliği, kablo çapları "
         "ölçüldü; UNO Q 1:1 kâğıt çıktıya tutuldu (enclosure README)", "hardware/enclosure/README.md"),
    Part("P12", "Elektronik kutusu kapağı v2", "Elektronik kutusu",
         {"tümü": _EN + "enclosure_lid.stl"}, "v2, 1 Ara 2026 (Konu 2)",
         "LED matris penceresi, eteği sıçramaya karşı; kablo çentikleri dilli", 1,
         "PLA (doğal veya şeffaf)", "Dosyadaki gibi, üst yüz tablada", 0.2, 3, 20, "Yok",
         [("H04", 4)],
         ["Kapak kablolar çentikteyken kapanır ve sallanmaz", "LED matris durumları pencereden okunur"],
         "OLCUM", "P11 ile aynı", "hardware/enclosure/README.md"),
    Part("P13", "AquaSentinel marka plakası", "Elektronik kutusu",
         {"tümü": _EN + "enclosure_brand_plate.stl"}, "v2, 1 Ara 2026 (Konu 2)",
         "Kutunun ön duvarında kabartma yazılı plaka", 1, "PLA (2 renk)",
         "Düz, yazı yukarı; 3,0 mm'de filament değiştir", 0.2, 3, 100, "Yok",
         [("H02", 2), ("H03", 2)],
         ["Yazı okunur, harf çizgileri kopuk değil", "2 vida kutunun ön duvarındaki deliklere oturur"],
         "DENEME", "", "hardware/enclosure/README.md"),
    Part("P14", "Kutu ayağı (12 mm)", "Elektronik kutusu",
         {"tümü": _EN + "enclosure_foot.stl"}, "v2, 1 Ara 2026 (Konu 2)",
         "Kutuyu levhadan 12 mm yükseltir (M3 × 25 içinden geçer)", 4, "PLA", "Dik", 0.2, 3, 100,
         "Yok", [],
         ["4 ayak aynı boyda (±0,2 mm), kutu sallanmıyor"], "DENEME", "", "hardware/enclosure/README.md"),
    Part("P15", "Tepsi köşe tutucusu", "Tepsi ve taban",
         {"tümü": "hardware/assembly/stl/tray_corner.stl"}, "1 Ara 2026 (Konu 2)",
         "Hazır tepsiyi delmeden levhada sabit yerde tutar; tepsi kaldırılıp boşaltılabilir", 4, "PLA",
         "Dosyadaki gibi, flanş tablada", 0.2, 3, 40, "Yok",
         [("H12", 3), ("H03", 3)],
         ["Tepsi dört tutucunun arasına oturur, kaydırınca oynamaz, düz yukarı kalkar"],
         "OLCUM", "Gerçek tepsinin dış ölçüsü (assembly README: yer tutucu 475 × 355 × 45)",
         "hardware/assembly/README.md"),

    # ---- Superseded: kept in the repo, never printed ----
    Part("X01", "Akış hücresi v1 (yapıştırma üst cam)", "Eski",
         {"3,5 mm": "hardware/flow-cell/stl/flow_cell_d3.5.stl", "4 mm": "hardware/flow-cell/stl/flow_cell_d4.stl",
          "5 mm": "hardware/flow-cell/stl/flow_cell_d5.stl"},
         "v1, Kas 2026", "Üst cam sökülemez; v2 (P05) yerine geçti", 0, "PLA", "-", 0.2, 4, 100, "-",
         status="ESKI", waits_for="Basmayın", owner_doc="hardware/flow-cell/README.md"),
]


# ---- Konu 1 parts (hardware/parts): metadata from their generated files, print settings and fasteners here ----
# Defaults chosen for one device: V-block valve adapter, lid gland probe holder, 4 mm scale target, ESP32-CAM.
# The tablet kit, strap adapter, rim clip, 5 mm target and the M5-fitting cell are alternatives (quantity 0).
# Parts that stand inside the spill tray are taped, not screwed: the tray is not drilled (assembly README).
_K1_SETTINGS = {  # id: (pid, group, layer, walls, infill, default qty or None for theirs, fasteners)
    "pump_seat": ("P16", "Pompa", 0.2, 3, 40, None, [("H16", 8)]),
    "pump_cradle": ("P17", "Pompa", 0.2, 3, 40, None, [("H15", 2)]),
    "valve_base": ("P18", "Valf", 0.2, 3, 40, None, [("H16", 4)]),
    "valve_v_adapter": ("P19", "Valf", 0.2, 3, 40, None, [("H04", 2), ("H03", 2), ("H15", 2)]),
    "valve_strap_adapter": ("P20", "Valf", 0.2, 3, 40, 0, [("H02", 2), ("H03", 2), ("H15", 2)]),
    "tube_clip_1": ("P21", "Hortum düzeni", 0.2, 3, 100, None, [("H10", 1)]),
    "tube_clip_3": ("P22", "Hortum düzeni", 0.2, 3, 100, None, [("H10", 1)]),
    "tube_clip_edge": ("P23", "Hortum düzeni", 0.2, 3, 100, None, []),
    "container_collar": ("P24", "Kaplar ve prob", 0.2, 3, 30, None, []),
    "lid_tube_gland": ("P25", "Kaplar ve prob", 0.2, 3, 100, None, []),
    "probe_lid_gland": ("P26", "Kaplar ve prob", 0.2, 3, 100, None, [("H02", 1), ("H03", 1)]),
    "probe_rim_clip": ("P27", "Kaplar ve prob", 0.2, 3, 100, 0, [("H04", 1), ("H03", 1)]),
    "esp32cam_adapter": ("P28", "Kamera tutucu", 0.2, 3, 100, None, [("H04", 4), ("H03", 4), ("H15", 1)]),
    "tablet_leg_foot": ("P29", "Tablet tutucu (alternatif)", 0.2, 3, 40, 0, []),
    "tablet_leg_spacer_40": ("P30", "Tablet tutucu (alternatif)", 0.2, 3, 40, 0, []),
    "tablet_leg_spacer_20": ("P31", "Tablet tutucu (alternatif)", 0.2, 3, 40, 0, []),
    "tablet_leg_spacer_10": ("P32", "Tablet tutucu (alternatif)", 0.2, 3, 40, 0, []),
    "tablet_leg_top": ("P33", "Tablet tutucu (alternatif)", 0.2, 3, 40, 0, []),
    "tablet_stop": ("P34", "Tablet tutucu (alternatif)", 0.2, 3, 100, 0, [("H12", 2), ("H03", 2)]),
    "led_corner": ("P35", "Işık: LED ve kabin", 0.2, 3, 100, None, [("H10", 1)]),
    "diffuser_frame": ("P36", "Işık: LED ve kabin", 0.2, 3, 100, None, [("H18", 1), ("H10", 1)]),
    "cab_corner_top": ("P37", "Işık: LED ve kabin", 0.2, 3, 100, None, [("H10", 1)]),
    "cab_edge_clip": ("P38", "Işık: LED ve kabin", 0.2, 3, 100, None, [("H10", 1)]),
    "cab_foot": ("P39", "Işık: LED ve kabin", 0.2, 3, 100, None, [("H10", 1)]),
    "cab_grommet": ("P40", "Işık: LED ve kabin", 0.2, 3, 100, None, []),
    "scale_target_d4": ("P41", "Kalibrasyon", 0.14, 3, 100, None, []),
    "scale_target_d5": ("P44", "Kalibrasyon", 0.14, 3, 100, 0, []),
    "flow_cell_alt_d4": ("P42", "Alternatif akış hücresi", 0.2, 4, 100, 0, [("H17", 2), ("H02", 4), ("H03", 4)]),
    "flow_cell_alt_d5": ("P43", "Alternatif akış hücresi", 0.2, 4, 100, 0, [("H17", 2), ("H02", 4), ("H03", 4)]),
}
_K1_STATUS = {"numune-basilabilir": "DENEME", "olcum-bekliyor": "OLCUM"}


def _konu1_details(md: str) -> dict:
    """Per-part 'Baskı' and 'Fiziksel kabul' lines from hardware/parts/PARCALAR.md (a generated file)."""
    out = {}
    for block in _re.split(r"\n### \d+\. ", md)[1:]:
        pid = _re.match(r"`([^`]+)`", block).group(1)
        fields = dict(_re.findall(r"- \*\*([^*]+):\*\* (.*)", block))
        out[pid] = fields
    return out


def _konu1_parts():
    base = _ROOT / "hardware" / "parts"
    data = _json.loads((base / "interfaces.json").read_text(encoding="utf-8"))
    details = _konu1_details((base / "PARCALAR.md").read_text(encoding="utf-8"))
    meas = data["measurements"]
    out = []
    for key, q in data["parts"].items():
        pid, group, layer, walls, infill, qty, hw = _K1_SETTINGS[key]
        d = details.get(key, {})
        note = d.get("Baskı", "")
        if note.lower().startswith("tekli ile aynı"):
            note = details.get("tube_clip_1", {}).get("Baskı", note)
        support = "Gerekli (nota bakın)" if "destek gerek" in note.lower() else "Yok"
        needs = q["needs"]
        wait = ("Ölçümler: " + "; ".join(f"{m} {meas[m]['what']}" for m in needs)) if needs else ""
        status = _K1_STATUS[q["status"]]
        if status == "DENEME" and needs:
            wait = "Önce 1 adet basılır, sonra kabul ölçütü. " + wait
        alt = qty == 0
        out.append(Part(
            pid, q["title"], group, {"tümü": "hardware/parts/" + q["stl"]}, "r1, 1 Ara 2026 (Konu 1)",
            (d.get("Oturduğu yer", "") or q["title"]) + (" — alternatif" if alt else ""),
            q["qty"] if qty is None else qty, "PLA", note or "Dosyadaki gibi (STL baskı yönünde)",
            layer, walls, infill, support, hw,
            [d["Fiziksel kabul"]] if d.get("Fiziksel kabul") else [], status, wait, "hardware/parts/PARCALAR.md"))
    return out


PARTS[-1:-1] = _konu1_parts()  # before the superseded entries
PARTS.sort(key=lambda p: (p.pid[0] == "X", p.pid))
