# Sipariş listesi (kategorilere göre)

Güncel: 16 Ara 2026 (vidalar ve filament; fiyatlar 30 Kas'tan). Kaynak: [`hardware/bom.md`](../../hardware/bom.md) v3. Sepeti Kerem yapacak ([#2](https://github.com/WulfaW/AquaSentinel/issues/2)); fiyatlar KDV dahil, WulfaW tek tek kontrol etti. Yarışma kuralı: Robotistan satıyorsa oradan alınır.

**16 Ara stok kontrolü:** D4184 MOSFET modülü, DS18B20 sensörü, 4×6 cm perfboard ve 20 cm M-F jumper Robotistan'da **tükendi**; yerlerine aşağıdaki muadiller yazıldı. Muadil satırlarının, vida, somun ve pul satırlarının fiyatları 16 Ara'nın, kalanlar 30 Kas'ın.

**Durum işaretleri:** ✅ Robotistan, onaylandı · 🔎 Robotistan'da ara (bulunduysa link yok) · 🛒 Başka yerden · 🏠 Önce evde bak · ⏸ Beklemede

## 1. Ana sistem parçaları

| Ürün | Adet | Birim TL | Durum / Link |
|---|---|---|---|
| Arduino UNO Q 4 GB | 1 | — | Mevcut |
| Peristaltik pompa NKP-DC-S10 (GROTHEN G328, 3×5 mm hortum) | 1 | 426,67 | ✅ https://www.robotistan.com/12v-peristaltik-sivi-pompasi-silikon-tup-nkp-dc-s10g |
| Su geçirmez DS18B20 sıcaklık sensörü, 1,2 m | 1 | 60,86 | 🛒 direnc.net (Robotistan'da tükendi): https://www.direnc.net/ds18b20-sicaklik-sensoru-su-gecirmez · ayrı kargo tutar; sensörsüz de cihaz çalışır |
| Normalde kapalı (NC) valf | 1 | — | ⏸ Royal Green yanıtı bekleniyor ([#50](https://github.com/WulfaW/AquaSentinel/issues/50)). **Pilot tipi (min. 0,02 MPa) valf alınmaz** |

## 2. Elektrik besleme

| Ürün | Adet | Birim TL | Durum / Link |
|---|---|---|---|
| 12 V **3 A** adaptör (5,5×2,1, merkez artı) | 1 | — | 🛒 Robotistan'da 3 A yok |
| DC dişi barrel jack, klemensli (kod 11911) | 1 | 9,88 | ✅ https://www.robotistan.com/klemens-cikisli-dc-female-barrel-jack-dc-female-barrel-to-wire-jack |
| KCD4 ışıklı anahtar 10 A, sarı (ana şalter, **yalnızca pompa/valf hattında**) | 1 | 18,52 | ✅ https://www.robotistan.com/kcd4-genis-isikli-anahtar-sari-10a |
| 5×20 mm 3 A cam sigorta | 5 | 1,48 | ✅ https://www.robotistan.com/5x20mm-16 |
| Hat içi sigorta tutucu (5×20) | 1 | — | 🛒 |
| 1000 µF 25 V kondansatör (stoğu sepette doğrula; yoksa 470–2200 µF ≥ 25 V) | 2 | 9,26 | ✅ https://www.robotistan.com/25v-1000uf-kondansator-paketi |

## 3. Pompa, valf ve sensör kontrol devresi

| Ürün | Adet | Birim TL | Durum / Link |
|---|---|---|---|
| LR7843 MOSFET modülü (valf, pompa, yedek; D4184 tükendiği için) | **3** | 52,44 | ✅ https://www.robotistan.com/lr7843-mosfet-kontrol-modulu · 3,3 V ile tetiklenir, 33 × 16 mm; uç adları IN, GND, V+, LOAD |
| 1N400x diyot (flyback, pompa ve valf) | 2–3 | — | 🏠 Evde yoksa: https://www.robotistan.com/1n4007-1000v-1a-aksiyel-tipli-diyot-paketi-10-adet (en az 50 adet, ≈46 TL) |
| 100 nF seramik kondansatör paketi (10'lu, motor paraziti) | 1 | 1,17 | ✅ https://www.robotistan.com/100nf-seramik-kondansator-paketi-10-adet |
| 4,7 kΩ direnç paketi (DS18B20 pull-up) | 1 | 0,25 | ✅ https://www.robotistan.com/14w-4k7-direnc-paketi-10-adet |
| 1 kΩ direnç paketi (transistör tabanı) | 1 | 0,25 | ✅ https://www.robotistan.com/14w-1k-direnc-paketi-10-adet |
| 10 kΩ direnç paketi (D5/D6 ve buzzer tabanı pull-down) | 1 | 0,25 | ✅ https://www.robotistan.com/14w-10k-direnc-paketi-10-adet |
| BC337-40 transistör (2 yedek) | 3 | 4,32 | ✅ https://www.robotistan.com/bc337-to92 |

## 4. Kullanıcı kontrolü ve uyarı

| Ürün | Adet | Birim TL | Durum / Link |
|---|---|---|---|
| Aktif buzzer TMB12A05 (4–8 V, 1 yedek) | 2 | 12,35 | ✅ https://www.robotistan.com/12mm-aktif-buzzer-devreli-buzzer |
| 16 mm basmalı buton, sarı (reset) | 1 | 11,11 | ✅ https://www.robotistan.com/16mm-plastik-basmali-buton-sari-modeli |

*Alınmayacaklar:* ayrı acil durdurma butonu (şalter bunu yapıyor), sızıntı sensörü (tepsi ve gözle takip).

## 5. Elektronik devre montaj malzemeleri

| Ürün | Adet | Birim TL | Durum / Link |
|---|---|---|---|
| Orta boy breadboard (400 delik) | 1 | 57,73 | ✅ https://www.robotistan.com/orta-boy-breadboard |
| Delikli pertinaks 5×10 cm, tek yüzlü (4×6 cm kesilecek) | 1 | 19,85 | ✅ https://www.robotistan.com/5x10-cm-delikli-pertinaks-tek-yuzlu |
| Perfboard 5×5 cm | 1 | 24,08 | ✅ https://www.robotistan.com/5x5cm-cift-yuzlu-pertinaks |
| 40 pin M-F jumper, 30 cm | 1 | 61,80 | ✅ https://www.robotistan.com/30cm-40-pin-ayrilabilen-disi-erkek-m-f-jumper-kablo-300-mm |
| 40 pin M-M jumper, 20 cm | 1 | 61,13 | ✅ https://www.robotistan.com/40-pin-ayrilabilen-erkek-erkek-m-m-jumper-kablo-200-mm |
| KF2EDGV 5,08 mm 2'li vidalı klemens | 6 | 8,09 | ✅ https://www.robotistan.com/kf2edgv-508-2p |
| Isıyla daralan makaron 2,5 mm, 1 m | 1 | 9,82 | ✅ https://www.robotistan.com/25-mm-makaron-1-metre |
| Isıyla daralan makaron 4,8 mm, 1 m | 1 | 15,00 | ✅ https://www.robotistan.com/4-mm-makaron-1-metre |
| M3 × 8 mm vida (10'lu; her hücre için 4 + kelepçe) | 2 paket | 0,75 | ✅ https://www.robotistan.com/m3-8mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 10 mm vida (10'lu) | 2 paket | 0,82 | ✅ https://www.robotistan.com/m3-10mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 12 mm vida (12 adet gerekli: tepsi köşeleri) | 2 paket (10'lu) | 1,34 | ✅ https://www.robotistan.com/m3-12mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 × 30 mm vida (4 adet gerekli: kutu kulakları → ayak → taban; Robotistan'da 25 mm yok, 30 mm'nin fazlası tabanın altından çıkar) | 1 paket (10'lu) | 3,43 | ✅ https://www.robotistan.com/m3-30mm-ysb-yildiz-silindirik-bas-metrik-vida-10-adet |
| M3 somun (50'li; 30 gerekli) | 1 | 0,96 | ✅ https://www.robotistan.com/m3-somun-50-adet |
| M3 pul (50'li; 4 gerekli) | 1 | 1,37 | ✅ https://www.robotistan.com/m3-pul-50-adet |
| 0,5–0,75 mm² kablo, kırmızı/siyah | 2 m'şer | — | 🛒 |
| Havya ve lehim teli | — | — | ✅ Ekipte var (30 Kas) |

## 6. Su taşıma sistemi

| Ürün | Adet | Durum |
|---|---|---|
| 3 × 5 mm gıda tipi silikon hortum, 2 m | 1 | 🛒 "silikon hortum 3x5" veya "akvaryum silikon hortum" |
| 3 mm dikenli hortum bağlantıları (düz/T) | 4–6 | 🛒 "3 mm hortum bağlantı" veya akvaryum hava hortumu bağlantısı |
| Hortum kelepçesi (çok sıkmayın) | 6–10 | 🛒 akvaryum dükkânı |
| Numune ve atık kapları (kapaklı, gıdaya uygun) | 2 | 🏠 / 🛒 |
| Damlama tepsisi | 1 | 🏠 / 🛒 |

## 7. Daphnia gözlem hücresi malzemeleri

| Ürün | Adet | Durum |
|---|---|---|
| PLA filament, doğal/düz renk, katkısız (tüm parçalar ≈ 570 g, yeniden baskı payıyla ≈ 740 g) | — | 🏠 Ekipte var, **satın alınmıyor** (önce makarayı tart). PETG yalnızca PLA hücre sızdırırsa veya PLA kutu 45 °C'yi geçerse, onayla |
| Cam mikroskop lamı 75×25 mm | 6–10 | 🛒 "mikroskop lamı 75x25" |
| ~200 µm naylon mesh (boyasız) | küçük parça | 🛒 "naylon filtre ağı 200 mikron" / "plankton ağı" |
| %100 akvaryum silikonu (küf önleyicisiz) | 1 tüp | 🛒 |
| ~~Silikon conta levhası~~ | — | **Gerekmez:** v2'de conta, oluğa konan ve önceden kürlenen akvaryum silikonu şeridi (veya 0,8 mm silikon kordon) |

## 8. Kamera ve aydınlatma

| Ürün | Adet | Durum |
|---|---|---|
| Tablet + DroidCam | 1 | Mevcut, şimdilik |
| A5 USB LED tracing pad (kendi USB şarjıyla) | 1 | 🛒 "A5 LED ışık pedi USB" |
| Mat siyah mukavva/köpük levha (ışık kabini) | 1 | 🏠 |
| ESP32-CAM OV5640 (kod 25288) | 1 | ⏸ **Satın alma onayı bekliyor** (Robotistan'ın cevabı + çek koşulları), 1.012,03 TL: https://www.robotistan.com/esp32-cam-wifi-bluetooth-gelistirme-karti-ov5640-kamera-modul |
| FTDI programlama kartı (3,3/5 V seçilebilir) | 1 | ⏸ 99,41 TL: https://www.robotistan.com/ftdi-programlama-karti-33v-5v-secilebilir |
| 5 V / 2 A USB şarj adaptörü (kameranın beslemesi) | 1 | 🏠 Evdekiyle; LM2596 alınmayacak |

Kamera kiti çekle alınacak ([#51](https://github.com/WulfaW/AquaSentinel/issues/51)); uygun çıkmazsa alınmaz, tablet devam eder. Kit dahil toplam ≈ 2.171,65 TL, çekten kalan ≈ 328 TL (çekin TL karşılığı doğrulanmadı).

## 9. Evde kontrol edilecekler

PLA makarasını tart · ~~multimetre~~ (ekipte var) · ~~havya ve lehim teli~~ (ekipte var) · 1N400x diyotlar · USB şarj adaptörü · kablo bağları ve etiket · kauçuk titreşim pedi

## Robotistan sepeti toplamı

| Grup | TL |
|---|---|
| 1. Ana sistem (pompa) | 426,67 |
| 2. Elektrik besleme (jack, şalter, 5 sigorta, 2 kondansatör) | 54,32 |
| 3. Kontrol devresi (3 MOSFET, 100 nF, dirençler, 3 BC337) | 172,20 |
| 4. Kullanıcı kontrolü (2 buzzer, buton) | 35,81 |
| 5. Devre montajı (breadboard … somun; pul, M3 × 12 ve M3 × 30 hariç) | 302,05 |
| **Toplam** (direnc.net'teki sensör hariç) | **≈ 991 TL** |

Multimetre ve havya ekipte olduğu için sepete eklenmiyor. 1.500 TL altında olduğu için kargo ücretli olabilir. Diyot (50'li paket ≈46 TL), M3 pul, M3 × 12 ve M3 × 30 toplama eklenmedi.
