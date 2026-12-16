# Sipariş listesi (tam, sipariş vermeye hazır)

Güncel: **16 Ara 2026**. Bütün linkler ve stok bu tarihte tek tek açılıp kontrol edildi; fiyatlar KDV dahil, o günün fiyatı. Kaynak: [`hardware/bom.md`](../../hardware/bom.md) ve [`hardware/production/baski-tablosu.md`](../../hardware/production/baski-tablosu.md) §3 (vidalar). Yarışma kuralı: Robotistan satıyorsa oradan alınır; Robotistan'da olmayan ya da tükenenler başka mağazadan.

Sepete eklerken stok bir daha değişmiş olabilir: "Tükendi" yazan çıkarsa bu dosyadaki muadile bakın ya da ekibe yazın.

## 1. Robotistan (tek sepet, ≈ 1.198 TL)

1.500 TL altı kargo ücretli olabilir.

### Pompa ve elektrik besleme

| Ürün | Adet | Birim TL | Link |
|---|---|---|---|
| Peristaltik pompa 12 V (NKP-DC-S10, 3×5 mm hortum) | 1 | 431,38 | https://www.robotistan.com/12v-peristaltik-sivi-pompasi-silikon-tup-nkp-dc-s10g |
| DC dişi jak, klemensli (5,5×2,1) | 1 | 9,99 | https://www.robotistan.com/klemens-cikisli-dc-female-barrel-jack-dc-female-barrel-to-wire-jack |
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

## 2. direnc.net (≈ 558 TL; Robotistan'da yok ya da tükendi)

| Ürün | Adet | TL | Link |
|---|---|---|---|
| 12 V 3 A adaptör, masa tipi (FSP, 5,5 mm fiş) | 1 | 496,80 | https://www.direnc.net/12v-3a-adaptor-masa-tipi |
| Su geçirmez DS18B20 sıcaklık sensörü, 1,2 m (Robotistan'da tükendi) | 1 | 60,86 | https://www.direnc.net/ds18b20-sicaklik-sensoru-su-gecirmez |

Adaptör gelince fişin ortasının **+** olduğunu multimetreyle ölçün (kablolama kontrolü E1).

## 3. Trendyol (su yolu, akış hücresi, ışık; ≈ 2.166 TL)

| Ürün | Adet | TL | Link |
|---|---|---|---|
| Gıda sınıfı silikon hortum 3×5 mm, 1 m | 2 | 238,99 | https://www.trendyol.com/dyzer/gida-sinifi-silikon-hortum-3x5-1-metre-ic-cap-3-mm-dis-cap-5-mm-p-1027654640 |
| Hortum bağlantı seti (1 düz + 1 T, yedek) | 1 | 53,00 | https://www.trendyol.com/renkmar/akvaryum-hava-hortumu-baglanti-seti-1-adet-duz-ek-1-adet-t-baglanti-p-1173241415 |
| Mikroskop lamı **76 × 26 mm**, 50 adet | 1 | 175,66 | https://www.trendyol.com/mr-crowley/lam-50-adet-1-kutu-kenari-rodajli-cam-boyutu-76x26m-3x1-mikroskop-icin-p-1155680719 |
| Akvaryum silikonu, şeffaf | 1 | 450,00 | https://www.trendyol.com/sista/akvaryum-silikonu-seffaf-1-adet-p-85585821 |
| 200 µm filtre torbası (polipropilen; şerit kesilecek) | 1 | 410,00 | https://www.trendyol.com/isis-filtre/isis-torba-filtre-pp-200-mikron-cap-7-boy-32-plastik-baslik-p-654480733 |
| A5 LED ışıklı çizim tableti (arka ışık) | 1 | 599,00 | https://www.trendyol.com/techtic/a5-led-isikli-cizim-kopyalama-cizim-yansitma-cizim-tahtasi-grafik-tahtasi-cizim-tableti-p-784561560 |

**Dikkat:**
- **Lam 76 × 26:** bu lamlar standart cebe girmez. Kerem hücre, kelepçe ve çerçeve numunesini [`stl/v2/slide_76x26/`](../../hardware/flow-cell/stl/v2/slide_76x26/) klasöründen basmalı. Gelince kalınlığı ölçün (1,0–1,2 mm olmalı).
- **Silikon:** ambalajda "küf önleyici", "anti-bakteriyel" ya da "fungisit" yazıyorsa kullanmayın (Daphnia'ya zararlı); o zaman başka saf akvaryum silikonu alın.
- **Filtre torbası:** ağ yerine keçe dokuluysa da hayvanları tutar ama daha çabuk tıkanır.
- **Bağlantı seti** 4 mm akvaryum hortumu için; 3 mm iç çaplı silikon hortum gerilerek geçer. Pompa hortumu doğrudan hücreye bağlanabiliyorsa hiç gerekmez.

## 4. Evden / ekipte var

| Ne | Not |
|---|---|
| Arduino UNO Q | Var |
| PLA filament | Var, ≈ 740 g gerekiyor (payla): **makarayı tartın**, satın alınmıyor |
| Multimetre, havya, lehim teli | Var |
| Tablet + DroidCam (kamera) | Var, şimdilik kullanılıyor |
| Tabletin ve LED panelin USB şarj adaptörleri | Evde |
| Numune ve atık kabı (kapaklı, gıdaya uygun), sızıntı tepsisi | Evde |
| Taban levhası (≈ 5 mm sunta/kontrplak/pleksi) | Evde ya da hırdavat |
| Çift taraflı köpük bant, aydınger/yağlı kâğıt, kauçuk ped, mat siyah mukavva | Evde |

## 5. Bilerek alınmayanlar

| Ürün | Neden |
|---|---|
| Normalde kapalı valf | 29 Kas kararı: Royal Green'in yanıtı gelmeden alınmıyor ([#50](https://github.com/WulfaW/AquaSentinel/issues/50)). Yoksa pompa durunca su da durur (ölçülecek). Pilot tipi valf hiç alınmaz |
| ESP32-CAM OV5640 + FTDI kartı | Karar bekliyor ([#51](https://github.com/WulfaW/AquaSentinel/issues/51)); tablet çalışıyor. Alınırsa: [ESP32-CAM](https://www.robotistan.com/esp32-cam-wifi-bluetooth-gelistirme-karti-ov5640-kamera-modul) 1.023,21 TL + [FTDI](https://www.robotistan.com/ftdi-programlama-karti-33v-5v-secilebilir) 100,51 TL + ayrı 5 V 2 A USB adaptör |
| PETG filament | Yalnızca PLA hücre sızdırırsa ya da PLA kutu 45 °C'yi geçerse |
| Ayrı acil durdurma butonu, sızıntı sensörü | Şalter ve tepsi bunu karşılıyor |

## Toplam

| Mağaza | TL |
|---|---|
| Robotistan | ≈ 1.198 |
| direnc.net | ≈ 558 |
| Trendyol (birkaç satıcı) | ≈ 2.166 |
| **Toplam (kargo hariç)** | **≈ 3.922** |

Değişen parçaların kablolamadaki karşılığı: LR7843 uç adları [`03-kablolama.md`](03-kablolama.md) ve [`hardware/wiring/README.md`](../../hardware/wiring/README.md).
