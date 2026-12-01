# Baskı tablosu (otomatik)

> Bu dosya `build_package.py` tarafından `parts.py` kaydından ve depodaki STL dosyalarından üretilir; elle düzenlemeyin. Ölçüler ve gramajlar **modelden hesaplanmıştır**, hiçbir parça henüz basılıp ölçülmedi. Dilimleyicinin verdiği gramaj esastır (bu tahmin genelde ±%20).

Durumlar: **Baskıya hazır (deneme)** (`DENEME`) · **Numuneler geçince** (`NUMUNE`) · **Ölçüm bekliyor** (`OLCUM`) · **Basılmaz (eski)** (`ESKI`). Hiçbir parça "üretime hazır" değildir; bir parça ancak kabul kriterleri fiziksel olarak sağlandığında ve sonuç #55'e yazıldığında onaylanır.

## 1. Parça listesi ve baskı ayarları

| No | Parça | Adet | Malzeme | Baskı yönü | Katman / duvar / dolgu | Destek | Ölçü (mm) | Gram | Durum |
|---|---|---|---|---|---|---|---|---|---|
| **P01** | Çerçeve uyum numunesi | 1 | PLA | Dosyadaki gibi, cep yukarıda | 0,20 / 4 / %100 | Yok | 81,4 × 49,4 × 2,1 | 4 | Baskıya hazır (deneme) |
| **P02** | Kulak (somun) numunesi | 1 | PLA | Dosyadaki gibi, somun yuvası tablada | 0,20 / 4 / %100 | Yok | 10,0 × 10,0 × 5,1 | 0 | Baskıya hazır (deneme) |
| **P03** | Elek yarığı numunesi | 1 | PLA | Dosyadaki gibi | 0,20 / 4 / %100 | Yok | 24,0 × 12,0 × 5,0 | 2 | Baskıya hazır (deneme) |
| **P04** | Hortum dikeni numunesi | 1 | PLA | Dosyadaki gibi | 0,20 / 4 / %100 | Önce desteksiz; sarkarsa yalnızca diken altına destek (z boşluğu 0,2) | 20,0 × 8,0 × 6,0 | 1 | Baskıya hazır (deneme) |
| **P05** | Akış hücresi v2, 4 mm | 1 | PLA | Dosyadaki gibi (düz alt yüz tablada) | 0,20 / 4 / %100 | Yok (P04 sarktıysa yalnızca diken altına) | 101,4 × 49,4 × 5,1 | 12 | Numuneler geçince |
| **P06** | Kelepçe, 4 mm hücre için | 1 | PLA | Dosyadaki gibi, düz | 0,20 / 4 / %100 | Yok | 64,0 × 49,4 × 3,0 | 8 | Numuneler geçince |
| **P07** | Akış hücresi v2, 5 mm (alternatif) | 0 (alternatif) | PLA | Dosyadaki gibi | 0,20 / 4 / %100 | Yok (P04 sarktıysa yalnızca diken altına) | 101,4 × 49,4 × 6,1 | 15 | Numuneler geçince |
| **P08** | Kelepçe, 5 mm hücre için (alternatif) | 0 (alternatif) | PLA | Dosyadaki gibi, düz | 0,20 / 4 / %100 | Yok | 64,0 × 49,4 × 2,0 | 6 | Numuneler geçince |
| **P09** | Kamera tutucu tabanı + kolon | 1 | PLA | Dosyadaki gibi, kolon yukarı (192 mm) | 0,20 / 4 / %25 | Yok; 5 mm brim | 130,0 × 105,0 × 192,0 | 76 | Numuneler geçince |
| **P10** | Kamera kızağı + kol + plaka | 1 | PLA | Dosyadaki gibi (kol tablada) | 0,20 / 4 / %25 | Yok | 54,0 × 77,8 × 30,0 | 20 | Numuneler geçince |
| **P11** | Elektronik kutusu tabanı | 1 | PLA (PETG varsa PETG) | Dosyadaki gibi, açık yüz yukarı | 0,20 / 3 / %20 | Yok | 174,8 × 98,8 × 40,4 | 81 | Ölçüm bekliyor |
| **P12** | Elektronik kutusu kapağı | 1 | PLA doğal/beyaz (şeffaf PETG varsa o) | Dosyadaki gibi, üst yüz tablada | 0,20 / 3 / %20 | Yok | 180,4 × 104,4 × 12,4 | 49 | Ölçüm bekliyor |

## 2. Parça ayrıntıları

### P01: Çerçeve uyum numunesi

- **Görevi:** Lam cebi, conta oluğu ve kulak deliklerinin hizası; delik/oluk kanalları yok
- **Revizyon:** v2, 1 Ara 2026 (somun yuvası düzeltmesi). Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: [`coupon_frame_fit.stl`](../../hardware/flow-cell/stl/v2/coupon_frame_fit.stl) (imza `4fad2f66`); lam 76×26: [`coupon_frame_fit.stl`](../../hardware/flow-cell/stl/v2/slide_76x26/coupon_frame_fit.stl) (imza `d699f692`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, cep yukarıda
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 81,4 × 49,4 × 2,1 mm, 2,89 cm³, tablaya temas 2008 mm², kapalı tek parça
- **Filament (tahmin):** 4 g, 1,3 m, ≈ 3 TL
- **Montaj malzemesi:** 1 × Cam lam (H01)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Lam ölçüldü (H01) ve doğru dosya seti seçildi
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3 (76×26: 82,4 × 32,4)
  - [ ] Lam elle zorlamadan girer, kenarlarda ≤ 0,5 mm boşluk
  - [ ] Conta oluğu baştan sona açık, tabanı düz
  - [ ] 4 adet Ø3,4 delikten M3 vida geçer; P06 kelepçenin delikleriyle hizalı
  - [ ] Cep derinliği ve lam kalınlığı kumpasla yazıldı: conta seçimi buna göre (Konu 3 tahmini: tolerans yığınının 81 kombinasyonundan 6'sında ezilme < %10, yani sızıntı riski; bkz. numune-duzeltme.md)

### P02: Kulak (somun) numunesi

- **Görevi:** M3 somun yuvası ve vida deliği
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** tümü: [`coupon_ear.stl`](../../hardware/flow-cell/stl/v2/coupon_ear.stl) (imza `0e6caed7`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, somun yuvası tablada
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 10,0 × 10,0 × 5,1 mm, 0,30 cm³, tablaya temas 48 mm², kapalı tek parça
- **Filament (tahmin):** 0 g, 0,1 m, ≈ 0 TL
- **Montaj malzemesi:** 1 × M3 × 8 vida (H02), 1 × M3 somun (H03)
- **Durum:** Baskıya hazır (deneme)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Somun yuvaya parmakla veya hafif bastırarak girer, döndürünce dönmez
  - [ ] M3 × 8 vida elle sonuna kadar dişler

### P03: Elek yarığı numunesi

- **Görevi:** 0,8 mm elek yarığının basılabildiğini gösterir
- **Revizyon:** v2, 30 Kas 2026 (tabanlı). Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** tümü: [`coupon_mesh_slot.stl`](../../hardware/flow-cell/stl/v2/coupon_mesh_slot.stl) (imza `e7d0d23b`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 24,0 × 12,0 × 5,0 mm, 1,40 cm³, tablaya temas 288 mm², kapalı tek parça
- **Filament (tahmin):** 2 g, 0,6 m, ≈ 1 TL
- **Montaj malzemesi:** 1 × Elek (mesh) (H07)
- **Durum:** Baskıya hazır (deneme)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Yarık 4 mm derinlik boyunca açık (ışığa tutunca görünür)
  - [ ] Elek şeridi yarığa kürdanla girer
  - [ ] Taban tek parça, iki yarım ayrılmıyor

### P04: Hortum dikeni numunesi

- **Görevi:** En riskli detay: 0,7 mm duvarlı, havada başlayan diken
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: [docs/mekanik-denetim.md](../../docs/mekanik-denetim.md)
- **Dosya:** tümü: [`coupon_barb.stl`](../../hardware/flow-cell/stl/v2/coupon_barb.stl) (imza `a0dad2a6`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Önce desteksiz; sarkarsa yalnızca diken altına destek (z boşluğu 0,2)
- **Model:** 20,0 × 8,0 × 6,0 mm, 0,53 cm³, tablaya temas 80 mm², kapalı tek parça
- **Filament (tahmin):** 1 g, 0,2 m, ≈ 1 TL
- **Montaj malzemesi:** 1 × Silikon hortum (H08)
- **Durum:** Baskıya hazır (deneme)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Ø1,6 delik baştan sona açık (0,8 mm tel geçer)
  - [ ] 3×5 hortum ≥ 5 mm itilerek takılır, hafif çekmede çıkmaz
  - [ ] Hortum takılıyken 10 kez hafif bükme: çatlak yok

### P05: Akış hücresi v2, 4 mm

- **Görevi:** Daphnia'nın izlendiği 40 × 15 × 4 mm hazne; alt cam yapıştırılı, üst cam sökülebilir
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: [`flow_cell_v2_d4.stl`](../../hardware/flow-cell/stl/v2/flow_cell_v2_d4.stl) (imza `677fc557`); lam 76×26: [`flow_cell_v2_d4.stl`](../../hardware/flow-cell/stl/v2/slide_76x26/flow_cell_v2_d4.stl) (imza `fda8e922`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi (düz alt yüz tablada)
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok (P04 sarktıysa yalnızca diken altına)
- **Model:** 101,4 × 49,4 × 5,1 mm, 9,07 cm³, tablaya temas 2003 mm², kapalı tek parça
- **Filament (tahmin):** 12 g, 4,0 m, ≈ 9 TL
- **Montaj malzemesi:** 2 × Cam lam (H01), 1 × Silikon conta (H06), 2 × Elek (mesh) (H07), 1 × Akvaryum silikonu (H09), 1 × Silikon hortum (H08)
- **Durum:** Numuneler geçince. Bekleyen: Lam ölçüldü (H01) ve doğru dosya seti seçildi; P01–P04 numuneleri geçti (#55)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3 (P09 tabanı buna göre)
  - [ ] Kuru delik testi: şırıngayla dolu, çıkış kapalı, 1 dk: cep tabanı, oluk dibi, diken çevresi kuru
  - [ ] Sızdırmazlık: üst cam + kelepçe ile 10 dk akış, kâğıt havlu kuru
  - [ ] Dik tutup doldurunca (çıkış yukarıda) haznede kabarcık kalmıyor
  - [ ] 48 sa statik sızıntı (#56) ve 48 sa Daphnia güvenlik testi (rehber 04)

### P06: Kelepçe, 4 mm hücre için

- **Görevi:** Üst camı contaya bastıran pencereli plaka (3 mm)
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: [`clamp_d4.stl`](../../hardware/flow-cell/stl/v2/clamp_d4.stl) (imza `9a28ca02`); lam 76×26: [`clamp_d4.stl`](../../hardware/flow-cell/stl/v2/slide_76x26/clamp_d4.stl) (imza `9ebdf67f`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, düz
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 64,0 × 49,4 × 3,0 mm, 6,50 cm³, tablaya temas 2165 mm², kapalı tek parça
- **Filament (tahmin):** 8 g, 2,8 m, ≈ 6 TL
- **Montaj malzemesi:** 4 × M3 × 8 vida (H02), 4 × M3 somun (H03)
- **Durum:** Numuneler geçince. Bekleyen: P01–P04 numuneleri geçti (#55)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Delikler P05 kulaklarıyla hizalı
  - [ ] Önce bu 3 mm kelepçe basılır (Konu 3 tahmini: 2 mm kelepçeden ~%40 az esner; ölçüm değil)
  - [ ] Vidalar sıkılınca plaka çerçeve kenarına oturur, cama baskı yok
  - [ ] 48 sa sonunda vidalar hâlâ sıkı (PLA sünmesi)

### P07: Akış hücresi v2, 5 mm (alternatif)

- **Görevi:** Kabarcık sorunu olursa: çıkış deliği daha yüksek
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: [`flow_cell_v2_d5.stl`](../../hardware/flow-cell/stl/v2/flow_cell_v2_d5.stl) (imza `c382950d`); lam 76×26: [`flow_cell_v2_d5.stl`](../../hardware/flow-cell/stl/v2/slide_76x26/flow_cell_v2_d5.stl) (imza `c4109e1a`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dosyadaki gibi
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok (P04 sarktıysa yalnızca diken altına)
- **Model:** 101,4 × 49,4 × 6,1 mm, 11,16 cm³, tablaya temas 2003 mm², kapalı tek parça
- **Filament (tahmin):** 15 g, 4,9 m, ≈ 11 TL
- **Montaj malzemesi:** 2 × Cam lam (H01), 1 × Silikon conta (H06), 2 × Elek (mesh) (H07), 1 × Akvaryum silikonu (H09)
- **Durum:** Numuneler geçince. Bekleyen: P01–P04 numuneleri geçti (#55); yalnızca 4 mm hücrede kabarcık kalırsa
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] P05 ile aynı

### P08: Kelepçe, 5 mm hücre için (alternatif)

- **Görevi:** 2 mm plaka; Konu 3 tahmini 0,04–0,22 mm esneme (kordon kuvveti varsayımlı); esnerse 4 mm hücreye dönün
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: [`clamp_d5.stl`](../../hardware/flow-cell/stl/v2/clamp_d5.stl) (imza `c738fe2a`); lam 76×26: [`clamp_d5.stl`](../../hardware/flow-cell/stl/v2/slide_76x26/clamp_d5.stl) (imza `8ca4f001`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, düz
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 64,0 × 49,4 × 2,0 mm, 4,33 cm³, tablaya temas 2165 mm², kapalı tek parça
- **Filament (tahmin):** 6 g, 1,9 m, ≈ 4 TL
- **Montaj malzemesi:** 4 × M3 × 8 vida (H02), 4 × M3 somun (H03)
- **Durum:** Numuneler geçince. Bekleyen: P07 basılırsa
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] P06 ile aynı; ayrıca pencere ortasında esneme yok

### P09: Kamera tutucu tabanı + kolon

- **Görevi:** Hücreyi LED panel üstünde 6 durdurucuyla konumlar; mm ölçekli kolon
- **Revizyon:** 1 Ara 2026. Tasarım kaynağı: [hardware/camera-holder/README.md](../../hardware/camera-holder/README.md)
- **Dosya:** lam 75×25: [`holder_base.stl`](../../hardware/camera-holder/stl/holder_base.stl) (imza `9c71bb3f`); lam 76×26: [`holder_base.stl`](../../hardware/camera-holder/stl/slide_76x26/holder_base.stl) (imza `b23aa3ad`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, kolon yukarı (192 mm)
- **Ayarlar:** katman 0,20 mm, 4 duvar, %25 dolgu, destek: Yok; 5 mm brim
- **Model:** 130,0 × 105,0 × 192,0 mm, 116,18 cm³, tablaya temas 12386 mm², kapalı tek parça
- **Filament (tahmin):** 76 g, 25,6 m, ≈ 57 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Numuneler geçince. Bekleyen: Basılmış P05 ölçüldü (±0,3 mm)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Hücre durdurucuların arasına zorlamadan girer ve dik çıkar (≤ 0,3 mm boşluk)
  - [ ] Kolon dik, ölçek çizgileri okunur
  - [ ] Işık penceresi haznenin tamamının altında

### P10: Kamera kızağı + kol + plaka

- **Görevi:** Kolonda kayar, M3 vidayla kilitlenir; evrensel kamera plakası (M3 ızgara, Ø22 pencere)
- **Revizyon:** 1 Ara 2026. Tasarım kaynağı: [hardware/camera-holder/README.md](../../hardware/camera-holder/README.md)
- **Dosya:** lam 75×25: [`holder_carriage.stl`](../../hardware/camera-holder/stl/holder_carriage.stl) (imza `84731275`); lam 76×26: [`holder_carriage.stl`](../../hardware/camera-holder/stl/slide_76x26/holder_carriage.stl) (imza `7acbf420`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi (kol tablada)
- **Ayarlar:** katman 0,20 mm, 4 duvar, %25 dolgu, destek: Yok
- **Model:** 54,0 × 77,8 × 30,0 mm, 26,47 cm³, tablaya temas 2627 mm², kapalı tek parça
- **Filament (tahmin):** 20 g, 6,8 m, ≈ 15 TL
- **Montaj malzemesi:** 1 × M3 × 8 vida (H02), 1 × M3 somun (H03)
- **Durum:** Numuneler geçince. Bekleyen: P09 ile birlikte; kamera adaptörü kamera seçilince (#51)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kolonda boşluksuz kayar; vida sıkılınca hafif itmede kaymaz
  - [ ] Kamera penceresi hazne ortasında (görüntüde ±2 mm)

### P11: Elektronik kutusu tabanı

- **Görevi:** UNO Q, breadboard, 2 MOSFET modülü, 12 V jak; kablo delikleri arka alt duvarda
- **Revizyon:** 29 Kas 2026. Tasarım kaynağı: [hardware/enclosure/README.md](../../hardware/enclosure/README.md)
- **Dosya:** tümü: [`enclosure_base.stl`](../../hardware/enclosure/stl/enclosure_base.stl) (imza `3904630d`)
- **Adet:** 1 · **Malzeme:** PLA (PETG varsa PETG) · **Yön:** Dosyadaki gibi, açık yüz yukarı
- **Ayarlar:** katman 0,20 mm, 3 duvar, %20 dolgu, destek: Yok
- **Model:** 174,8 × 98,8 × 40,4 mm, 96,87 cm³, tablaya temas 17270 mm², kapalı tek parça
- **Filament (tahmin):** 81 g, 27,2 m, ≈ 60 TL
- **Montaj malzemesi:** 4 × M3 × 6–8 vida (H05), 1 × Çift taraflı bant (H10)
- **Durum:** Ölçüm bekliyor. Bekleyen: UNO Q kâğıt çıktıyla karşılaştırıldı; MOSFET modülü ölçüldü (sipariş bekliyor)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] UNO Q ayaklara oturur, USB-C kesiti fişle hizalı
  - [ ] PLA basıldıysa: 1 sa çalışmadan sonra kutu içi < 45 °C (PLA ~55 °C'de yumuşar)
  - [ ] MOSFET modülleri yuvalara girer (≤ 42 × 21 mm)

### P12: Elektronik kutusu kapağı

- **Görevi:** 0,6 mm LED matris penceresi, Ø16 reset butonu, buzzer delikleri
- **Revizyon:** 29 Kas 2026. Tasarım kaynağı: [hardware/enclosure/README.md](../../hardware/enclosure/README.md)
- **Dosya:** tümü: [`enclosure_lid.stl`](../../hardware/enclosure/stl/enclosure_lid.stl) (imza `70651eea`)
- **Adet:** 1 · **Malzeme:** PLA doğal/beyaz (şeffaf PETG varsa o) · **Yön:** Dosyadaki gibi, üst yüz tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %20 dolgu, destek: Yok
- **Model:** 180,4 × 104,4 × 12,4 mm, 52,43 cm³, tablaya temas 18544 mm², kapalı tek parça
- **Filament (tahmin):** 49 g, 16,4 m, ≈ 36 TL
- **Montaj malzemesi:** 4 × M3 × 10 vida (H04)
- **Durum:** Ölçüm bekliyor. Bekleyen: P11 ile aynı
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kapak tabana oturur, 4 vida kolonlara girer
  - [ ] LED matris 0,6 mm pencereden okunur (doğal PLA ışık geçirir)
  - [ ] 16 mm buton deliğe oturur

### X01: Akış hücresi v1 (yapıştırma üst cam)

- **Görevi:** Üst cam sökülemez; v2 (P05) yerine geçti
- **Revizyon:** v1, Kas 2026. Tasarım kaynağı: [hardware/flow-cell/README.md](../../hardware/flow-cell/README.md)
- **Dosya:** 3,5 mm: [`flow_cell_d3.5.stl`](../../hardware/flow-cell/stl/flow_cell_d3.5.stl) (imza `e56fbecf`); 4 mm: [`flow_cell_d4.stl`](../../hardware/flow-cell/stl/flow_cell_d4.stl) (imza `5cf68896`); 5 mm: [`flow_cell_d5.stl`](../../hardware/flow-cell/stl/flow_cell_d5.stl) (imza `3a477e6c`)
- **Durum:** Basılmaz (eski). Basmayın

## 3. Montaj malzemesi (bir tam cihaz)

Numuneler (P01–P04) aynı vida ve somunları ödünç kullanır, alternatifler (adet 0) sayılmaz.

| No | Malzeme | Özellik | Adet | Kaynak | Not |
|---|---|---|---|---|---|
| H01 | Cam lam | 75 × 25 veya 76 × 26 mm, 1,0–1,2 mm kalın | 2 | BOM #27 | Kumpasla ölçün: dosya seti buna göre seçilir (mekanik-denetim 2.1) |
| H02 | M3 × 8 vida | ISO 4762 / DIN 912 imbus veya DIN 7985 yıldız, paslanmaz tercih | 5 | BOM #21 | Kelepçe (4) ve kamera kızağı (1) |
| H03 | M3 somun | ISO 4032 / DIN 934, 5,5 mm anahtar ağzı, 2,4 mm | 5 | BOM #21 (satırda somun yok) | Altıgen yuvalar 5,9 mm |
| H04 | M3 × 10 vida | Kutu kapağı köşe kolonları | 4 | BOM #21 |  |
| H05 | M3 × 6–8 vida | UNO Q'yu 8 mm ayaklara bağlar (2,6 mm delik, sac vidası da olur) | 4 | BOM #21 |  |
| H06 | Silikon conta | 0,8 mm silikon kordon **veya** kürlenmiş akvaryum silikonu boncuğu | 1 | BOM #25 | 1 mm kordon kullanmayın (%50 ezilme) |
| H07 | Elek (mesh) | Naylon veya paslanmaz, ~200 µm göz | 2 | BOM #26 | Hücre başına 2 şerit, 17,7 × 4,0 mm (4 mm hücre) |
| H08 | Silikon hortum | Gıdaya uygun, 3 mm iç × 5 mm dış | 1 | BOM #23 |  |
| H09 | Akvaryum silikonu | %100 silikon, küf önleyici katkısız | 1 | BOM #25 | Alt camı yapıştırma; tam kürlenmeden Daphnia ile temas yok |
| H10 | Çift taraflı bant | Köpüksüz ince bant | 2 | elde | Breadboard ve MOSFET modülleri, tutucu tabanı LED panele |
| H11 | LED panel | A5 USB ışık masası (kendi USB adaptöründe) | - | BOM #22 | Dış ölçüsü bilinmiyor: görsellerde yer tutucu |

## 4. Filament ve maliyet

Referans fiyat: BOM #16 PETG, 743,79 TL/kg (27 Kas 2026). PLA ekipte zaten var; fiyatı depoda olmadığı için aynı TL/kg ile gösterildi (gerçek ek harcama yok). Tahmine %5 etek/brim payı dahil; son satır ayrıca %30 yeniden baskı payı ekler.

| Grup | Parçalar | PLA (g) | PETG (g) | Metre | TL |
|---|---|---|---|---|---|
| Akış hücresi v2: numuneler | P01, P02, P03, P04 | 7 | 0 | 2,2 | 5 |
| Akış hücresi v2 | P05, P06 | 20 | 0 | 6,8 | 15 |
| Kamera tutucu | P09, P10 | 97 | 0 | 32,4 | 72 |
| Elektronik kutusu | P11, P12 | 130 | 0 | 43,6 | 97 |
| **Toplam** | | **254** | **0** | **85,1** | **189** |
| Yeniden baskı payıyla (×1,30) | | 330 | 0 | 110,6 | 245 |

Alternatifler (P07, P08) basılırsa: +20 g.

Sonuç: yeniden baskı payıyla bile toplam 1 kg'ın altında. Ekipte PETG yok (mekanik-denetim, 1 Ara), bu yüzden kutu da PLA'dan basılabilir: **filament satın almak gerekmiyor**. Kutunun PETG tercihi yalnızca ısı içindir; PLA kutuda iç sıcaklık ölçülür (P11 kabul kriteri).
