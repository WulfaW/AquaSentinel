# Sipariş listesi (tam, sipariş vermeye hazır)

Güncel: **16 Ara 2026**. Bütün linkler ve stok bu tarihte tek tek açılıp kontrol edildi; fiyatlar KDV dahil, o günün fiyatı. Kaynak: [`hardware/bom.md`](../../hardware/bom.md) ve [`hardware/production/baski-tablosu.md`](../../hardware/production/baski-tablosu.md) §3 (vidalar). Takım kararı (16 Ara): **sipariş yalnızca Robotistan'dan**, orada olmayanlar evden/okuldan; **kamera ESP32-CAM OV5640**.

Sepete eklerken stok bir daha değişmiş olabilir: "Tükendi" yazan çıkarsa bu dosyadaki muadile bakın ya da ekibe yazın.

## 1. Robotistan sepeti (≈ 2.540 TL)

1.500 TL üzeri olduğu için kargo ücretsiz (sitedeki duyuru).

### Pompa ve elektrik besleme

| Ürün | Adet | Birim TL | Link |
|---|---|---|---|
| Peristaltik pompa 12 V (NKP-DC-S10, 3×5 mm hortum) | 1 | 431,38 | https://www.robotistan.com/12v-peristaltik-sivi-pompasi-silikon-tup-nkp-dc-s10g |
| DC dişi jak, klemensli (5,5×2,1; biri 12 V girişi, biri kamera beslemesi) | 2 | 9,99 | https://www.robotistan.com/klemens-cikisli-dc-female-barrel-jack-dc-female-barrel-to-wire-jack |
| KCD4 ışıklı anahtar 10 A (ana şalter) | 1 | 18,73 | https://www.robotistan.com/kcd4-genis-isikli-anahtar-sari-10a |
| 5×20 mm 3 A cam sigorta | 5 | 1,50 | https://www.robotistan.com/5x20mm-16 |
| Sigorta yuvası 5×20, pertinaksa lehimlenen (güç pertinaksına) | 1 | 26,84 | https://www.robotistan.com/sigorta-yuvasi-5x20mm-180-pcb-montaj |
| 1000 µF 25 V kondansatör | 2 | 9,36 | https://www.robotistan.com/25v-1000uf-kondansator-paketi |

### Kontrol devresi

| Ürün | Adet | Birim TL | Link |
|---|---|---|---|
| **LR7843 MOSFET modülü** (valf, pompa, yedek; D4184 tükendiği için) | 3 | 52,44 | https://www.robotistan.com/lr7843-mosfet-kontrol-modulu |
| 100 nF seramik kondansatör paketi | 1 | 1,19 | https://www.robotistan.com/100nf-seramik-kondansator-paketi-10-adet |
| 4,7 kΩ direnç paketi | 1 | 0,25 | https://www.robotistan.com/14w-4k7-direnc-paketi-10-adet |
| 1 kΩ direnç paketi | 1 | 0,25 | https://www.robotistan.com/14w-1k-direnc-paketi-10-adet |
| 10 kΩ direnç paketi | 1 | 0,25 | https://www.robotistan.com/14w-10k-direnc-paketi-10-adet |
| BC337-40 transistör (2 yedek) | 3 | 4,37 | https://www.robotistan.com/bc337-to92 |
| Aktif buzzer TMB12A05 (1 yedek) | 2 | 12,49 | https://www.robotistan.com/12mm-aktif-buzzer-devreli-buzzer |
| 16 mm basmalı buton, sarı (reset) | 1 | 11,24 | https://www.robotistan.com/16mm-plastik-basmali-buton-sari-modeli |
| 1N4007 diyot (2 gerekli) | — | 0,94 | **Yalnızca evde yoksa:** https://www.robotistan.com/1n4007-1000v-1a-aksiyel-tipli-diyot-paketi-10-adet |

### Montaj malzemesi

| Ürün | Adet | Birim TL | Link |
|---|---|---|---|
| Orta boy breadboard (ilk deneme için) | 1 | 58,37 | https://www.robotistan.com/orta-boy-breadboard |
| Pertinaks 5×5 cm (güç tarafı) | 1 | 24,35 | https://www.robotistan.com/5x5cm-cift-yuzlu-pertinaks |
| Delikli pertinaks 5×10 cm (4×6 cm kesilecek, sinyal tarafı; 4×6 tükendi) | 1 | 19,85 | https://www.robotistan.com/5x10-cm-delikli-pertinaks-tek-yuzlu |
| Jumper kablo erkek-erkek, 20 cm | 1 | 61,80 | https://www.robotistan.com/40-pin-ayrilabilen-erkek-erkek-m-m-jumper-kablo-200-mm |
| Jumper kablo dişi-erkek, 30 cm (20 cm tükendi) | 1 | 61,80 | https://www.robotistan.com/30cm-40-pin-ayrilabilen-disi-erkek-m-f-jumper-kablo-300-mm |
| Vidalı klemens KF2EDGV 2'li | 6 | 8,18 | https://www.robotistan.com/kf2edgv-508-2p |
| Erkek pin header 2×20 (pertinaksa, kesilerek kullanılır) | 1 | 18,73 | https://www.robotistan.com/2x20-erkek-pin-header |
| 20 AWG silikon kablo, 1 m kırmızı + 1 m siyah (güç kabloları) | 2 | 42,45 | https://www.robotistan.com/20-awg-1-metre-siyah-ve-kirmizi-silikon-kablo |
| Makaron 2,5 mm, 1 m | 1 | 9,93 | https://www.robotistan.com/25-mm-makaron-1-metre |
| Makaron 4,8 mm, 1 m | 1 | 15,17 | https://www.robotistan.com/4-mm-makaron-1-metre |
| Kablo bağı, 100 adet (150 mm) | 1 | 57,43 | https://www.robotistan.com/kucuk-kablo-bagi-paketi-100-adet-150mm |

### Vida, somun, pul (bir tam cihaz)

Sayfadaki "10'lu paket" bilgisini sepette kontrol edin; adet kolonu gereken sayıyı karşılar.

| Ürün | Gerekli | Sepete | Birim TL | Link |
|---|---|---|---|---|
| M3 × 6 vida (UNO Q) | 4 | 1 paket | 1,20 | https://www.robotistan.com/m3-6mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 8 vida (hücre kelepçesi, kamera, plaka, prob) | 8 | 2 paket | 1,17 | https://www.robotistan.com/m3-8mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 10 vida (kutu kapağı, adaptörler) | 10 | 2 paket | 2,23 | https://www.robotistan.com/m3-10mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 12 vida (tepsi köşeleri) | 12 | 2 paket | 1,34 | https://www.robotistan.com/m3-12mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 25 vida (kutu kulağı → ayak → levha) | 4 | 1 paket (tek tek satılıyorsa 4) | 1,71 | https://www.robotistan.com/m3-25mm-yildiz-basli-civata |
| M3 somun, 50 adet | 30 | 1 | 1,30 | https://www.robotistan.com/m3-somun-50-adet |
| M3 pul, 50 adet | 4 | 1 | 1,37 | https://www.robotistan.com/m3-pul-50-adet |

### Kamera (ESP32-CAM)

| Ürün | Adet | Birim TL | Link |
|---|---|---|---|
| ESP32-CAM OV5640 kamera kartı | 1 | 1023,71 | https://www.robotistan.com/esp32-cam-wifi-bluetooth-gelistirme-karti-ov5640-kamera-modul |
| FTDI programlama kartı (mini USB) | 1 | 100,56 | https://www.robotistan.com/ftdi-programlama-karti-33v-5v-secilebilir |
| Mini USB kablo, 50 cm (FTDI için) | 1 | 59,96 | https://www.robotistan.com/mini-usb-kablo-50cm |
| 5 V 2 A adaptör (yalnızca kamera; 12 V hattına bağlanmaz) | 1 | 147,40 | https://www.robotistan.com/5v-2a-dc-adaptor-55mm-x-21mm-1-metre-kablo |

- Besleme: 5 V adaptör → DC dişi jak → kameranın `5V` ve `GND` pinleri (dişi-erkek jumper). Bağlamadan önce ölçün: ortası +, yaklaşık 5 V.
- Yazılım: Arduino IDE'de ESP32 paketinin **CameraWebServer** örneği yüklenir; uygulamada `camera_source` = `http://<kamera-ip>:81/stream`.
- Henüz denenmedi: 5–10 cm'de netlik (lensi elle çevirmek gerekebilir) ve görüntü hızı. Tablet yedek kalsın.

## 2. Evden / ekipte var

| Ne | Not |
|---|---|
| Arduino UNO Q | Var |
| PLA filament | Var, ≈ 740 g gerekiyor (payla): **makarayı tartın**, satın alınmıyor |
| Multimetre, havya, lehim teli | Var |
| Tablet + DroidCam | Var, kamera denenene kadar yedek |
| LED panelin USB şarj adaptörü | Evde |
| Numune ve atık kabı (kapaklı, gıdaya uygun), sızıntı tepsisi | Evde |
| Taban levhası (≈ 5 mm sunta/kontrplak/pleksi) | Evde ya da hırdavat |
| Çift taraflı köpük bant, aydınger/yağlı kâğıt, kauçuk ped, mat siyah mukavva | Evde |

## 3. Robotistan'da satılmayanlar: sipariş edilmiyor, elden bulunacak

16 Ara'da Robotistan'da aranıp bulunamayan ya da tükenmiş olanlar. **12 V adaptör olmadan cihaz çalışmaz.**

| Ne | Nereden | Not |
|---|---|---|
| **12 V adaptör, en az 2 A**, fiş 5,5×2,1 mm, ortası + | Evdeki eski modem/monitör adaptörü | Üstündeki etikette 12 V yazmalı. İlk bağlamadan önce multimetreyle ölçün (E1). Robotistan'daki 12 V adaptörler tükenmiş ya da satışta değil |
| Silikon hortum 3 mm iç × 5 mm dış, 1–2 m | Akvaryumcu / eczane / medikal | Pompanın kendi hortumu yetmezse |
| Mikroskop lamı, 2+ adet | Okul laboratuvarı | Ölçüp dosyayı seçin: 75×25 ise `stl/v2/`, 76×26 ise `stl/v2/slide_76x26/` |
| Akvaryum silikonu (%100, küf önleyicisiz) | Akvaryumcu / hırdavat | |
| ~200 µm ağ | İnce naylon tül / süzgeç bezi | Göz açıklığı tahmini; yavruların geçip geçmediğine bakın |
| Arka ışık | İkinci bir telefon/tabletin beyaz ekranı ya da evdeki LED panel | Denenmedi; parlaklık sabit kalmalı |
| DS18B20 sıcaklık sensörü | Şimdilik yok | Robotistan'da tükendi. Cihaz onsuz çalışır, su sıcaklığı kaydedilmez |

## 4. Bilerek alınmayanlar

| Ürün | Neden |
|---|---|
| Normalde kapalı valf | 29 Kas kararı: Royal Green'in yanıtı gelmeden alınmıyor ([#50](https://github.com/WulfaW/AquaSentinel/issues/50)). Yoksa pompa durunca su da durur (ölçülecek). Pilot tipi valf hiç alınmaz |
| PETG filament | Yalnızca PLA hücre sızdırırsa ya da PLA kutu 45 °C'yi geçerse |
| Ayrı acil durdurma butonu, sızıntı sensörü | Şalter ve tepsi bunu karşılıyor |

## Toplam

**Robotistan, tek sepet: ≈ 2.540 TL** ( diyot paketi gerekirse +0,94 TL). Başka mağazadan sipariş yok.

Değişen parçaların kablolamadaki karşılığı: LR7843 uç adları [`03-kablolama.md`](03-kablolama.md) ve [`hardware/wiring/README.md`](../../hardware/wiring/README.md).
