# Bütünleşik cihaz (montaj modeli)

AquaSentinel'in bütün parçalarını tek koordinat sisteminde birleştiren parametrik model: **ıslak bölge** (hazır sızıntı tepsisi içinde) ve **kuru bölge** (tepsi dışında, yükseltilmiş elektronik kutusu) hazır bir taban levhası üzerinde. **Tasarım; hiçbir parça basılmadı, montaj denenmedi.** Islak bölgedeki tutucular `hardware/parts` (Konu 1) betiğinden kurulu yönde alınır (pompa ped yuvası + beşik + pedler, valf tabanı + V adaptör, kap yuvaları, kapak geçişleri, LED köşeleri, difüzör çerçevesi, ESP32-CAM adaptörü, kabin konum ayakları, kabin ölçüleri). Pompa, valf, kaplar, LED panel ve ESP32-CAM kartı ölçülmediği için gövdeleri zarftır.

![Birleşik cihaz](renders/assembled_iso.png)

| Dosya | |
|---|---|
| [`assembly.py`](assembly.py) | Yerleşim (`Layout`), parça listesi, entegrasyon kontrolleri, GLB çıktısı |
| [`drawings.py`](drawings.py) | Ölçülü teknik resimler (`--drawings`) |
| `aquasentinel_assembly.glb` | Montajlı model, **her parça ayrı node** (`NN_anahtar`), mm, z yukarı. Tarayıcıda: https://gltf-viewer.donmccurdy.com |
| `aquasentinel_exploded.glb` | Patlatılmış model |
| [`parts.json`](parts.json) | Numaralı parça listesi: ad, adet, kaynak, durum, STL dosyası, boyut, konum |
| `stl/tray_corner.stl` | Tepsi köşe tutucusu (×4) |
| [`renders/`](renders/) | 10 görünüm (aşağıda) |
| [`drawings/`](drawings/) | Genel montaj resmi + elektronik kutusu teknik resmi |
| [`render/`](render/) | three.js + headless Chromium ile render betiği |

```bash
python hardware/assembly/assembly.py --drawings       # kontroller + GLB + parts.json + teknik resimler
cd hardware/assembly/render && npm install three@0.169.0 playwright && node render.mjs   # renderlar
```

STEP verilmedi: model mesh tabanlı (manifold3d); mesh'ten STEP yalnızca üçgenli yüzey olur, CAD'de düzenlenemez. Düzenlenecek kaynak Python betikleridir; görüntüleme ve çakışma kontrolü için GLB yeterli.

## Yerleşim kararları

| Karar | Neden |
|---|---|
| Taban: **hazır 5 mm PVC köpük levha (Forex) ya da kontrplak, 740 × 400 mm kesim** | Basmak gereksiz ve pahalı; levha düz, delinir, beyaz yüzeyi temiz görünür. M3 vida + altta somun (köpükte vida tutmaz) |
| Tepsi: **hazır plastik tepsi**, iç ölçü yer tutucu 470 × 350 × 45 mm (ışık kabini 314 × 224 + yanında pompa/valf + önde iki kap + arkada 20 mm hortum şeridi bunu gerektiriyor; daha küçük tepsi bulunursa `Layout` küçültülür, kontroller sığıp sığmadığını söyler) | Sızıntı tek yere toplanır. Tepsi delinmez; 4 basılı köşe tutucusu onu levhada sabit yerde tutar, kaldırıp boşaltılabilir |
| Elektronik kutusu tepsinin **dışında**, 25 mm boşluk, **12 mm ayaklar üstünde** | Islak/kuru ayrımı; kutuya giden kablolar aradaki boşlukta aşağı sarkar (damla döngüsü), tepsiden gelen su levhaya damlar, kutuya ulaşmaz |
| Kablo çentikleri kutunun **tepsiye bakan** sol duvarında, 12 V jak **arka** duvarda | Kısa ve düzenli kablo yolu; adaptör kablosu cihazın arkasından gelir |
| Pompa tepside, 25 mm yükseltili ped yuvasında, kauçuk pedler üstünde, kamera tutucudan ≥ 20 mm uzak ve ışık kabininin dışında | Hortum yırtılırsa su tepsiye düşer; titreşim yalnızca tepsi tabanından geçebilir, kauçuk ped onu keser (Konu 1 ile kararlaştırıldı) |
| LED panel + difüzör + kamera tutucu + hücre tepsinin arka-solunda, ışık kabini (5 kenarlı kapak, 4 konum ayağına oturur) bunların üstüne; pompa ve valf kabinin dışında, sağda | Kamera geometrisi tutucunun ölçekli kolonuyla sabit; kabin oda ışığını keser ve tek parça kalkar |
| Hortumlar kabine **arka paneldeki 46 × 20 mm çentikten** girer/çıkar, kabinin arkasındaki 20 mm şeritten pompaya ve atığa gider; kapların üstünden z ≈ 110 mm'de geçer | Kabin kaldırılınca hortum sökülmez; hiçbir hortum kap kapağının, pompanın, valfin üstüne basmaz (kontrol ediliyor) |
| Numune ve atık kapları (Ø90 yer tutucu) basılı kap yuvalarında, tepsinin önünde | Üstlerinde hiçbir şey yok: düz yukarı kaldırılıp çıkar (kontrol ediliyor) |
| Marka plakası kutunun ön duvarında | Önden görünür (kontrol ediliyor), kutuya vidalı, ayrı renk basılabilir |

## Kontroller (her derlemede, CI'da)

650 kontrol: her parça kapalı katı; kutu, kapak, ayaklar ve plaka tepsi izdüşümünün dışında; kutu tabanı levhadan ≥ 10 mm yukarıda; ıslak parçalar (LED panel, tutucu, hücre, pompa, valf, kaplar) tepsinin içinde; hiçbir katı parça çakışmıyor (yapıştırılan lam/hücre gibi tasarım gereği temaslar hariç); kabin tutucu, hücre ve kamerayı örtüyor; pompa tutucudan ≥ 20 mm ve kabin dışında; kaplar ve akış hücresi engelsiz yukarı kalkıyor; kablo çentikleri tepsiye bakıyor; her şey levhanın üstünde; marka plakasının önü açık; hortum ve kablo güzergâhları kaplardan, pompadan, valften, tepsi duvarından, tutucudan ve kabinden geçmiyor (kabin yer tutucusunda iki hortum yarığı var: sağ duvar giriş, ön duvar çıkış; Konu 1'in kabininde de olmalı). Test: `vision/tests/test_enclosure_assembly.py`.

Bu kontroller **yer tutucu ölçülerle** yapılıyor: gerçek tepsi, kaplar, LED panel ve pompa ölçülünce `Layout` güncellenir ve kontroller yeniden çalışır.

## Görünümler

| | |
|---|---|
| ![](renders/exploded_iso.png) Patlatılmış (numaralar `parts.json` ve teknik resimdeki listeyle aynı) | ![](renders/assembled_iso_cabinet.png) Işık kabiniyle |
| ![](renders/view_top.png) Üstten | ![](renders/view_front.png) Önden |
| ![](renders/view_side.png) Yandan | ![](renders/assembled_back_iso.png) Arkadan (12 V girişi) |
| ![](renders/enclosure_exploded.png) Elektronik kutusu patlatılmış | ![](renders/wet_zone_detail.png) Hücre ve kamera tutucu |

Teknik resimler: [`drawings/device_general_arrangement.png`](drawings/device_general_arrangement.png) (üst/ön/yan, ana ölçüler, levhadaki M3 delikleri, parça listesi), [`drawings/enclosure_v2_drawing.png`](drawings/enclosure_v2_drawing.png).

## Konu 1 parçalarıyla uyum

Montaj `hardware/parts/parts.py`'yi import edip parçaları kurulu yönde yerleştiriyor; çakışma, ıslak bölge, güzergâh ve çıkarılabilirlik kontrolleri bu gerçek parçalarla geçiyor. Bulunan uyumsuzluk: **difüzör çerçevesinin 2,0 mm takviye kenarı**, kamera tutucu tabanının oturduğu kenarın tam altında; `hardware/parts` tutucuyu 1,2 mm'ye koyuyor, gerçekte 2,0 mm'ye oturur (hücre 0,8 mm daha yüksek, mm/px kalibrasyonu çerçeve takılıyken yapılacağı için ölçüme etkisi yok). Montaj 2,0 mm kullanıyor; Konu 1'e bildirildi.

## Ölçülmesi gerekenler (ölçülmeden "üretime hazır" değil)

| Parça | Modeldeki değer | Etkisi |
|---|---|---|
| Sızıntı tepsisi (hazır) | iç 380 × 280 × 45 mm | levha boyu, köşe tutucular, her şeyin yeri |
| A5 LED panel | 240 × 170 × 6 mm | tutucunun yeri, kabin ölçüsü |
| Numune / atık kabı | Ø90 × 80 mm | kap yuvası, ön sıra |
| Pompa (Kamoer NKP), valf (#50), ESP32-CAM | zarf (`hardware/parts` Params) | beşik/V adaptör ölçüleri; bkz. [PARCALAR.md](../parts/PARCALAR.md) |
| Elektronik kutusu kalemleri | bkz. [enclosure README](../enclosure/README.md#measure-before-printing-the-build-lists-these-too) | |

Açık konu: BOM satır 35 "atık kabı hücre çıkışından aşağıda" diyor. Modelde atık kabı tepsi tabanında ama ağzı (~80 mm) hücre çıkışından (~25 mm) yüksekte; pompa itiyor, durduğunda pompa makaraları hattı kapatıyor. Bu yerleşimin akışa etkisi fiziksel denemede doğrulanmalı (akış ekibi).

## Montaj sırası (kısa; resimli rehber Konu 4'te)

1. Levhayı kes, tepsiyi ortala, 4 köşe tutucusunun ve 4 kutu ayağının deliklerini levhaya işaretle (genel montaj resmi), Ø3,4 del.
2. Köşe tutucularını M3 × 10 + somunla vidala; tepsiyi oturt.
3. Elektronik kutusunu kur ([enclosure README](../enclosure/README.md)), ayaklarla levhaya M3 × 20 + somunla bağla.
4. Tepside: LED panel → kamera tutucu → hücre; pompa ped yuvası, valf braketi, kaplar.
5. Hortumlar: numune → valf → pompa → hücre girişi → hücre çıkışı → atık. Kablolar: kutudan aşağı sarkıt (damla döngüsü), tepsi kenarından içeri.
6. Işık kabinini en son tak.
