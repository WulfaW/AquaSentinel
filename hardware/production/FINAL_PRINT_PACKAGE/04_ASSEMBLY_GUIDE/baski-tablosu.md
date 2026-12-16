# Baskı tablosu (otomatik)

> Bu dosya `build_package.py` tarafından `parts.py` kaydından ve depodaki STL dosyalarından üretilir; elle düzenlemeyin. Ölçüler ve gramajlar **modelden hesaplanmıştır**, hiçbir parça henüz basılıp ölçülmedi. Dilimleyicinin verdiği gramaj esastır (bu tahmin genelde ±%20).

Durumlar: **Baskıya hazır (deneme)** (`DENEME`) · **Numuneler geçince** (`NUMUNE`) · **Ölçüm bekliyor** (`OLCUM`) · **Basılmaz (eski)** (`ESKI`). Hiçbir parça "üretime hazır" değildir; bir parça ancak kabul kriterleri fiziksel olarak sağlandığında ve sonuç #55'e yazıldığında onaylanır.

## 1. Parça listesi ve baskı ayarları

| No | Parça | Adet | Malzeme | Baskı yönü | Katman / duvar / dolgu | Destek | Ölçü (mm) | Gram | Konu 3 denetimi | Durum |
|---|---|---|---|---|---|---|---|---|---|---|
| **P01** | Çerçeve uyum numunesi | 1 | PLA | Dosyadaki gibi, cep yukarıda | 0,20 / 4 / %100 | Yok | 81,4 × 49,4 × 2,1 | 4 | 0 bloklayıcı, 1 uyarı | Baskıya hazır (deneme) |
| **P02** | Kulak (somun) numunesi | 1 | PLA | Dosyadaki gibi, somun yuvası tablada | 0,20 / 4 / %100 | Yok | 10,0 × 10,0 × 5,1 | 0 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P03** | Elek yarığı numunesi | 1 | PLA | Dosyadaki gibi | 0,20 / 4 / %100 | Yok | 24,0 × 12,0 × 5,0 | 2 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P04** | Hortum dikeni numunesi | 1 | PLA | Dosyadaki gibi | 0,20 / 4 / %100 | Önce desteksiz; sarkarsa yalnızca diken altına destek (z boşluğu 0,2) | 20,0 × 8,0 × 6,0 | 1 | 0 bloklayıcı, 2 uyarı | Baskıya hazır (deneme) |
| **P05** | Akış hücresi v2, 4 mm | 1 | PLA | Dosyadaki gibi (düz alt yüz tablada) | 0,20 / 4 / %100 | Diken altı P04 sonucuna göre (Konu 3: z = 0,3 mm'de 4 havada katman uyarısı); başka yerde yok | 101,4 × 49,4 × 5,1 | 12 | 0 bloklayıcı, 3 uyarı | Numuneler geçince |
| **P06** | Kelepçe, 4 mm hücre için | 1 | PLA | Dosyadaki gibi, düz | 0,20 / 4 / %100 | Yok | 64,0 × 49,4 × 3,0 | 8 | 0 bloklayıcı | Numuneler geçince |
| **P07** | Akış hücresi v2, 5 mm (alternatif) | 0 (alternatif) | PLA | Dosyadaki gibi | 0,20 / 4 / %100 | Diken altı P04 sonucuna göre (Konu 3: z = 0,3 mm'de 4 havada katman uyarısı); başka yerde yok | 101,4 × 49,4 × 6,1 | 15 | 0 bloklayıcı, 2 uyarı | Numuneler geçince |
| **P08** | Kelepçe, 5 mm hücre için (alternatif) | 0 (alternatif) | PLA | Dosyadaki gibi, düz | 0,20 / 4 / %100 | Yok | 64,0 × 49,4 × 2,0 | 6 | 0 bloklayıcı | Numuneler geçince |
| **P09** | Kamera tutucu tabanı + kolon | 1 | PLA | Dosyadaki gibi, kolon yukarı (192 mm) | 0,20 / 4 / %25 | Yok; 5 mm brim | 130,0 × 105,0 × 192,0 | 76 | 0 bloklayıcı | Numuneler geçince |
| **P10** | Kamera kızağı + kol + plaka | 1 | PLA | Dosyadaki gibi (kol tablada) | 0,20 / 4 / %25 | Yok | 54,0 × 77,8 × 30,0 | 20 | 0 bloklayıcı | Numuneler geçince |
| **P11** | Elektronik kutusu tabanı v2 | 1 | PLA | Dosyadaki gibi, taban tablada | 0,20 / 3 / %20 | Yok (şalter deliği üstü 22 mm köprü) | 204,8 × 138,8 × 44,4 | 110 | 0 bloklayıcı, 1 uyarı | Ölçüm bekliyor |
| **P12** | Elektronik kutusu kapağı v2 | 1 | PLA (doğal veya şeffaf) | Dosyadaki gibi, üst yüz tablada | 0,20 / 3 / %20 | Yok | 210,4 × 122,4 × 16,4 | 66 | 0 bloklayıcı | Ölçüm bekliyor |
| **P13** | AquaSentinel marka plakası | 1 | PLA (2 renk) | Düz, yazı yukarı; 3,0 mm'de filament değiştir | 0,20 / 3 / %100 | Yok | 128,0 × 24,0 × 4,0 | 13 | 0 bloklayıcı, 2 uyarı | Baskıya hazır (deneme) |
| **P14** | Kutu ayağı (12 mm) | 4 | PLA | Dik | 0,20 / 3 / %100 | Yok | 10,0 × 10,0 × 12,0 | 1 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P15** | Tepsi köşe tutucusu | 4 | PLA | Dosyadaki gibi, flanş tablada | 0,20 / 3 / %40 | Yok | 42,0 × 42,0 × 12,0 | 5 | 0 bloklayıcı | Ölçüm bekliyor |
| **P16** | Pompa ped yuvası (25 mm yükselti, tepsi içi) | 1 | PLA | Taban tablada, sütunlar ve köşe direkleri yukarı, destek yok | 0,20 / 3 / %40 | Yok | 77,0 × 69,0 × 35,0 | 43 | 0 bloklayıcı, 1 uyarı | Ölçüm bekliyor |
| **P17** | Pompa beşiği (Kamoer NKP-DC-S10) | 1 | PLA | Plaka tablada, destek yok; V yüzeyleri 45° | 0,20 / 3 / %40 | Yok | 60,0 × 52,0 × 28,0 | 19 | 0 bloklayıcı, 1 uyarı | Ölçüm bekliyor |
| **P18** | Modüler valf tabanı (M3 ızgara, 20 mm bacak) | 1 | PLA | Ters basılır (plaka yüzü tablada, bacaklar yukarı); somun yuvaları üstte açık, destek yok | 0,20 / 3 / %40 | Yok | 64,0 × 44,0 × 25,0 | 18 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P19** | Valf adaptörü: V-blok (yuvarlak gövde Ø10–32) | 1 | PLA | Plaka tablada, destek yok | 0,20 / 3 / %40 | Yok | 40,0 × 40,0 × 18,5 | 10 | 0 bloklayıcı, 10 uyarı | Ölçüm bekliyor |
| **P20** | Valf adaptörü: düz plaka + kablo bağı (köşeli gövde) | 0 (alternatif) | PLA | Plaka tablada, destek yok | 0,20 / 3 / %40 | Yok | 40,0 × 40,0 × 6,0 | 5 | 0 bloklayıcı | Ölçüm bekliyor |
| **P21** | Hortum klipsi, tekli (3 × 5 mm silikon) | 6 | PLA | Hortum ekseni dik basılır (halka katman katman değil, katman içinde; kırılma riski düşük, denenmedi) | 0,20 / 3 / %100 | Yok | 10,6 × 24,8 × 8,0 | 1 | 0 bloklayıcı, 1 uyarı | Baskıya hazır (deneme) |
| **P22** | Hortum klipsi, üçlü tarak | 2 | PLA | Hortum ekseni dik basılır (halka katman katman değil, katman içinde; kırılma riski düşük, denenmedi) | 0,20 / 3 / %100 | Yok | 10,6 × 45,4 × 8,0 | 2 | 0 bloklayıcı, 1 uyarı | Baskıya hazır (deneme) |
| **P23** | Hortum klipsi, tepsi kenarına geçmeli | 4 | PLA | Profil dik basılır | 0,20 / 3 / %100 | Yok | 14,5 × 13,9 × 8,0 | 1 | 0 bloklayıcı, 1 uyarı | Ölçüm bekliyor |
| **P24** | Numune / atık kabı yuvası (bilezik) | 2 | PLA | Tablada, destek yok | 0,20 / 3 / %30 | Yok | 103,1 × 106,8 × 14,0 | 11 | 0 bloklayıcı | Ölçüm bekliyor |
| **P25** | Kapak hortum geçişi (havalandırma delikli) | 2 | PLA | Flanş tablada, destek yok | 0,20 / 3 / %100 | Yok | 20,0 × 20,0 × 6,1 | 1 | 0 bloklayıcı | Ölçüm bekliyor |
| **P26** | DS18B20 prob tutucu (kapak geçişi, M3 sıkma vidalı) | 1 | PLA | Flanş tablada, destek yok | 0,20 / 3 / %100 | Yok | 20,0 × 20,0 × 10,7 | 3 | 0 bloklayıcı, 1 uyarı | Ölçüm bekliyor |
| **P27** | DS18B20 prob tutucu (kapaksız kap kenarı klipsi) | 0 (alternatif) | PLA | Kanca yukarı, destek yok | 0,20 / 3 / %100 | Yok | 14,0 × 19,7 × 17,0 | 3 | 0 bloklayıcı, 1 uyarı | Ölçüm bekliyor |
| **P28** | ESP32-CAM OV5640 adaptörü (kamera tutucu plakasına) | 1 | PLA | Plaka tablada; raylardaki oluk 0,8 mm çıkıntı, destek yok | 0,20 / 3 / %100 | Yok | 50,0 × 42,0 × 14,4 | 10 | 0 bloklayıcı | Ölçüm bekliyor |
| **P29** | Tablet rafı ayağı: foot (20 mm) | 0 (alternatif) | PLA | Dik, destek yok | 0,20 / 3 / %40 | Yok | 34,0 × 34,0 × 26,0 | 7 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P30** | Tablet rafı ayağı: spacer (40 mm) | 0 (alternatif) | PLA | Dik, destek yok | 0,20 / 3 / %40 | Yok | 18,0 × 18,0 × 46,0 | 9 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P31** | Tablet rafı ayağı: spacer (20 mm) | 0 (alternatif) | PLA | Dik, destek yok | 0,20 / 3 / %40 | Yok | 18,0 × 18,0 × 26,0 | 5 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P32** | Tablet rafı ayağı: spacer (10 mm) | 0 (alternatif) | PLA | Dik, destek yok | 0,20 / 3 / %40 | Yok | 18,0 × 18,0 × 16,0 | 3 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P33** | Tablet rafı ayağı: top (10 mm) | 0 (alternatif) | PLA | Dik, destek yok | 0,20 / 3 / %40 | Yok | 40,0 × 40,0 × 35,0 | 16 | 0 bloklayıcı | Ölçüm bekliyor |
| **P34** | Tablet konum durdurucu (L) | 0 (alternatif) | PLA | Tablada | 0,20 / 3 / %100 | Yok | 50,0 × 50,0 × 9,0 | 6 | 0 bloklayıcı | Ölçüm bekliyor |
| **P35** | LED panel köşe yuvası | 4 | PLA | Tablada | 0,20 / 3 / %100 | Yok | 45,0 × 45,0 × 7,0 | 3 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P36** | Difüzör çerçevesi (aydınger/yağlı kâğıt) | 1 | PLA | Tablada, 0,2 mm katman | 0,20 / 3 / %100 | Yok | 128,0 × 102,0 × 1,2 | 17 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P37** | Işık kabini üst köşe açısı (3 yönlü, dıştan) | 4 | PLA | Üst yüz tablada, duvarlar dik, destek yok | 0,20 / 3 / %100 | Yok | 20,0 × 20,0 × 20,0 | 3 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P38** | Işık kabini dikey kenar açısı (dıştan, 40 mm) | 8 | PLA | Profil tablada | 0,20 / 3 / %100 | Yok | 20,0 × 20,0 × 40,0 | 4 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P39** | Işık kabini konum ayağı (kabin üstten geçer) | 4 | PLA | Tablada | 0,20 / 3 / %100 | Yok | 40,0 × 40,0 × 6,0 | 2 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P40** | Işık kabini hortum/kablo geçişi | 1 | PLA | Dış flanş tablada | 0,20 / 3 / %100 | Yok | 58,0 × 26,0 × 7,0 | 8 | 0 bloklayıcı | Ölçüm bekliyor |
| **P41** | Ölçek referansı (4 mm hücre yerine) | 1 | PLA | Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar | 0,14 / 3 / %100 | Yok | 81,4 × 31,4 × 4,0 | 9 | 0 bloklayıcı | Baskıya hazır (deneme) |
| **P42** | Alternatif akış hücresi, hazır M5 bağlantılı (4 mm) | 0 (alternatif) | PLA | v2 gibi alt yüz tablada; dikey soketler destek istemez | 0,20 / 4 / %100 | Yok | 109,4 × 49,4 × 12,0 | 17 | 0 bloklayıcı | Ölçüm bekliyor |
| **P43** | Alternatif akış hücresi, hazır M5 bağlantılı (5 mm) | 0 (alternatif) | PLA | v2 gibi alt yüz tablada; dikey soketler destek istemez | 0,20 / 4 / %100 | Yok | 109,4 × 49,4 × 12,0 | 20 | 0 bloklayıcı | Ölçüm bekliyor |
| **P44** | Ölçek referansı (5 mm hücre yerine) | 0 (alternatif) | PLA | Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar | 0,14 / 3 / %100 | Yok | 81,4 × 31,4 × 4,6 | 10 | 0 bloklayıcı | Baskıya hazır (deneme) |

## 2. Parça ayrıntıları

### P01: Çerçeve uyum numunesi

- **Görevi:** Lam cebi, conta oluğu ve kulak deliklerinin hizası; delik/oluk kanalları yok
- **Revizyon:** v2, 1 Ara 2026 (somun yuvası düzeltmesi). Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: `coupon_frame_fit.stl` (depoda: hardware/flow-cell/stl/v2/coupon_frame_fit.stl) (imza `4fad2f66`); lam 76×26: `coupon_frame_fit.stl` (depoda: hardware/flow-cell/stl/v2/slide_76x26/coupon_frame_fit.stl) (imza `d699f692`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, cep yukarıda
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 81,4 × 49,4 × 2,1 mm, 2,89 cm³, tablaya temas 2008 mm², kapalı tek parça
- **Filament (tahmin):** 4 g, 1,3 m, ≈ 3 TL
- **Montaj malzemesi:** 1 × Cam lam (H01)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Lam ölçüldü (H01) ve doğru dosya seti seçildi
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok; uyarılar: 34 thin skin area(s) under 0.6 mm, thinnest 0.50 mm at (5.3, -10.8, 0.0)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3 (76×26: 82,4 × 32,4)
  - [ ] Lam elle zorlamadan girer, kenarlarda ≤ 0,5 mm boşluk
  - [ ] Conta oluğu baştan sona açık, tabanı düz
  - [ ] 4 adet Ø3,4 delikten M3 vida geçer; delik aralıkları kumpasla dosyadakiyle aynı (P06 ile hizalama P06 basılınca doğrulanır)
  - [ ] Cep derinliği ve lam kalınlığı kumpasla yazıldı: conta seçimi buna göre (Konu 3 tahmini: tolerans yığınının 81 kombinasyonundan 6'sında ezilme < %10, yani sızıntı riski; bkz. numune-duzeltme.md)

### P02: Kulak (somun) numunesi

- **Görevi:** M3 somun yuvası ve vida deliği
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** tümü: `coupon_ear.stl` (depoda: hardware/flow-cell/stl/v2/coupon_ear.stl) (imza `0e6caed7`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, somun yuvası tablada
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 10,0 × 10,0 × 5,1 mm, 0,30 cm³, tablaya temas 48 mm², kapalı tek parça
- **Filament (tahmin):** 0 g, 0,1 m, ≈ 0 TL
- **Montaj malzemesi:** 1 × M3 × 8 vida (H02), 1 × M3 somun (H03)
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Somun yuvaya parmakla veya hafif bastırarak girer, döndürünce dönmez
  - [ ] M3 × 8 vida elle sonuna kadar dişler

### P03: Elek yarığı numunesi

- **Görevi:** 0,8 mm elek yarığının basılabildiğini gösterir
- **Revizyon:** v2, 30 Kas 2026 (tabanlı). Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** tümü: `coupon_mesh_slot.stl` (depoda: hardware/flow-cell/stl/v2/coupon_mesh_slot.stl) (imza `e7d0d23b`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 24,0 × 12,0 × 5,0 mm, 1,40 cm³, tablaya temas 288 mm², kapalı tek parça
- **Filament (tahmin):** 2 g, 0,6 m, ≈ 1 TL
- **Montaj malzemesi:** 1 × Elek (mesh) (H07)
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Yarık 4 mm derinlik boyunca açık (ışığa tutunca görünür)
  - [ ] Elek şeridi yarığa kürdanla girer
  - [ ] Taban tek parça, iki yarım ayrılmıyor

### P04: Hortum dikeni numunesi

- **Görevi:** En riskli detay: 0,7 mm duvarlı, havada başlayan diken
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: docs/mekanik-denetim.md (depoda: docs/mekanik-denetim.md)
- **Dosya:** tümü: `coupon_barb.stl` (depoda: hardware/flow-cell/stl/v2/coupon_barb.stl) (imza `a0dad2a6`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Önce desteksiz; sarkarsa yalnızca diken altına destek (z boşluğu 0,2)
- **Model:** 20,0 × 8,0 × 6,0 mm, 0,53 cm³, tablaya temas 80 mm², kapalı tek parça
- **Filament (tahmin):** 1 g, 0,2 m, ≈ 1 TL
- **Montaj malzemesi:** 1 × Silikon hortum (H08)
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok; uyarılar: 2 floating layer pieces (printed in mid-air) from z = 1.3 mm: needs support there or a different orientation; 16 thin wall area(s) under 0.8 mm, thinnest 0.70 mm at (13.7, 1.1, 2.0)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Ø1,6 delik baştan sona açık (0,8 mm tel geçer)
  - [ ] 3×5 hortum ≥ 5 mm itilerek takılır, hafif çekmede çıkmaz
  - [ ] Hortum takılıyken 10 kez hafif bükme: çatlak yok

### P05: Akış hücresi v2, 4 mm

- **Görevi:** Daphnia'nın izlendiği 40 × 15 × 4 mm hazne; alt cam yapıştırılı, üst cam sökülebilir
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: `flow_cell_v2_d4.stl` (depoda: hardware/flow-cell/stl/v2/flow_cell_v2_d4.stl) (imza `677fc557`); lam 76×26: `flow_cell_v2_d4.stl` (depoda: hardware/flow-cell/stl/v2/slide_76x26/flow_cell_v2_d4.stl) (imza `fda8e922`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi (düz alt yüz tablada)
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Diken altı P04 sonucuna göre (Konu 3: z = 0,3 mm'de 4 havada katman uyarısı); başka yerde yok
- **Model:** 101,4 × 49,4 × 5,1 mm, 9,07 cm³, tablaya temas 2003 mm², kapalı tek parça
- **Filament (tahmin):** 12 g, 4,0 m, ≈ 9 TL
- **Montaj malzemesi:** 2 × Cam lam (H01), 1 × Silikon conta (H06), 2 × Elek (mesh) (H07), 1 × Akvaryum silikonu (H09), 1 × Silikon hortum (H08)
- **Durum:** Numuneler geçince. Bekleyen: Lam ölçüldü (H01) ve doğru dosya seti seçildi; P01–P04 numuneleri geçti (#55)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: 4 floating layer pieces (printed in mid-air) from z = 0.3 mm: needs support there or a different orientation; unsupported reach up to 5.3 mm at z = 0.5 (x 44.7..46.0, y -0.8..0.8): a bridge of up to 11 mm or a cantilever; > 10 mm cantilever needs support; 24 thin wall area(s) under 0.8 mm, thinnest 0.70 mm at (-49.4, 1.1, 3.0)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3; 76×26 setinde 82,4 × 32,4 (P09 tabanı buna göre)
  - [ ] Kuru delik testi: şırıngayla dolu, çıkış kapalı, 1 dk: cep tabanı, oluk dibi, diken çevresi kuru
  - [ ] Sızdırmazlık: üst cam + kelepçe ile 10 dk akış, kâğıt havlu kuru
  - [ ] Dik tutup doldurunca (çıkış yukarıda) haznede kabarcık kalmıyor
  - [ ] 48 sa statik sızıntı (#56) ve 48 sa Daphnia güvenlik testi (rehber 04)

### P06: Kelepçe, 4 mm hücre için

- **Görevi:** Üst camı contaya bastıran pencereli plaka (3 mm)
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: `clamp_d4.stl` (depoda: hardware/flow-cell/stl/v2/clamp_d4.stl) (imza `9a28ca02`); lam 76×26: `clamp_d4.stl` (depoda: hardware/flow-cell/stl/v2/slide_76x26/clamp_d4.stl) (imza `9ebdf67f`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, düz
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 64,0 × 49,4 × 3,0 mm, 6,50 cm³, tablaya temas 2165 mm², kapalı tek parça
- **Filament (tahmin):** 8 g, 2,8 m, ≈ 6 TL
- **Montaj malzemesi:** 4 × M3 × 8 vida (H02), 4 × M3 somun (H03)
- **Durum:** Numuneler geçince. Bekleyen: P01–P04 numuneleri geçti (#55)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Delikler P05 kulaklarıyla hizalı
  - [ ] Önce bu 3 mm kelepçe basılır (Konu 3 tahmini: 2 mm kelepçeden ~%40 az esner; ölçüm değil)
  - [ ] Vidalar sıkılınca plaka çerçeve kenarına oturur, cama baskı yok
  - [ ] 48 sa sonunda vidalar hâlâ sıkı (PLA sünmesi)

### P07: Akış hücresi v2, 5 mm (alternatif)

- **Görevi:** Kabarcık sorunu olursa: çıkış deliği daha yüksek
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: `flow_cell_v2_d5.stl` (depoda: hardware/flow-cell/stl/v2/flow_cell_v2_d5.stl) (imza `c382950d`); lam 76×26: `flow_cell_v2_d5.stl` (depoda: hardware/flow-cell/stl/v2/slide_76x26/flow_cell_v2_d5.stl) (imza `c4109e1a`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dosyadaki gibi
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Diken altı P04 sonucuna göre (Konu 3: z = 0,3 mm'de 4 havada katman uyarısı); başka yerde yok
- **Model:** 101,4 × 49,4 × 6,1 mm, 11,16 cm³, tablaya temas 2003 mm², kapalı tek parça
- **Filament (tahmin):** 15 g, 4,9 m, ≈ 11 TL
- **Montaj malzemesi:** 2 × Cam lam (H01), 1 × Silikon conta (H06), 2 × Elek (mesh) (H07), 1 × Akvaryum silikonu (H09)
- **Durum:** Numuneler geçince. Bekleyen: P01–P04 numuneleri geçti (#55); yalnızca 4 mm hücrede kabarcık kalırsa
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: 4 floating layer pieces (printed in mid-air) from z = 0.3 mm: needs support there or a different orientation; 28 thin wall area(s) under 0.8 mm, thinnest 0.70 mm at (-49.4, 1.1, 3.0)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] P05 ile aynı

### P08: Kelepçe, 5 mm hücre için (alternatif)

- **Görevi:** 2 mm plaka; Konu 3 tahmini 0,04–0,22 mm esneme (kordon kuvveti varsayımlı); esnerse 4 mm hücreye dönün
- **Revizyon:** v2, 30 Kas 2026. Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** lam 75×25: `clamp_d5.stl` (depoda: hardware/flow-cell/stl/v2/clamp_d5.stl) (imza `c738fe2a`); lam 76×26: `clamp_d5.stl` (depoda: hardware/flow-cell/stl/v2/slide_76x26/clamp_d5.stl) (imza `8ca4f001`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, düz
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 64,0 × 49,4 × 2,0 mm, 4,33 cm³, tablaya temas 2165 mm², kapalı tek parça
- **Filament (tahmin):** 6 g, 1,9 m, ≈ 4 TL
- **Montaj malzemesi:** 4 × M3 × 8 vida (H02), 4 × M3 somun (H03)
- **Durum:** Numuneler geçince. Bekleyen: P07 basılırsa
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] P06 ile aynı; ayrıca pencere ortasında esneme yok

### P09: Kamera tutucu tabanı + kolon

- **Görevi:** Hücreyi LED panel üstünde 6 durdurucuyla konumlar; mm ölçekli kolon
- **Revizyon:** 1 Ara 2026 (durdurucu 4 mm, Konu 3 bulgusu #1 düzeltildi). Tasarım kaynağı: hardware/camera-holder/README.md (depoda: hardware/camera-holder/README.md)
- **Dosya:** lam 75×25: `holder_base.stl` (depoda: hardware/camera-holder/stl/holder_base.stl) (imza `fd6142d4`); lam 76×26: `holder_base.stl` (depoda: hardware/camera-holder/stl/slide_76x26/holder_base.stl) (imza `287bec8b`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, kolon yukarı (192 mm)
- **Ayarlar:** katman 0,20 mm, 4 duvar, %25 dolgu, destek: Yok; 5 mm brim
- **Model:** 130,0 × 105,0 × 192,0 mm, 115,95 cm³, tablaya temas 12386 mm², kapalı tek parça
- **Filament (tahmin):** 76 g, 25,5 m, ≈ 57 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Numuneler geçince. Bekleyen: Basılmış P05 ölçüldü (±0,3 mm)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Hücre durdurucuların arasına zorlamadan girer ve dik çıkar (≤ 0,3 mm boşluk)
  - [ ] Kolon dik, ölçek çizgileri okunur
  - [ ] Işık penceresi haznenin tamamının altında

### P10: Kamera kızağı + kol + plaka

- **Görevi:** Kolonda kayar, M3 vidayla kilitlenir; evrensel kamera plakası (M3 ızgara, Ø22 pencere)
- **Revizyon:** 1 Ara 2026. Tasarım kaynağı: hardware/camera-holder/README.md (depoda: hardware/camera-holder/README.md)
- **Dosya:** lam 75×25: `holder_carriage.stl` (depoda: hardware/camera-holder/stl/holder_carriage.stl) (imza `84731275`); lam 76×26: `holder_carriage.stl` (depoda: hardware/camera-holder/stl/slide_76x26/holder_carriage.stl) (imza `7acbf420`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi (kol tablada)
- **Ayarlar:** katman 0,20 mm, 4 duvar, %25 dolgu, destek: Yok
- **Model:** 54,0 × 77,8 × 30,0 mm, 26,47 cm³, tablaya temas 2627 mm², kapalı tek parça
- **Filament (tahmin):** 20 g, 6,8 m, ≈ 15 TL
- **Montaj malzemesi:** 1 × M3 × 8 vida (H02), 1 × M3 somun (H03)
- **Durum:** Numuneler geçince. Bekleyen: P09 ile birlikte; kamera adaptörü kamera seçilince (#51)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kolonda boşluksuz kayar; vida sıkılınca hafif itmede kaymaz
  - [ ] Kamera penceresi hazne ortasında (görüntüde ±2 mm)

### P11: Elektronik kutusu tabanı v2

- **Görevi:** UNO Q, 3 × MOSFET modülü, 2 pertinaks, KCD4 şalter, 12 V jak, reset butonu, buzzer; kulaklardan ayaklarla levhaya
- **Revizyon:** v2, 1 Ara 2026 (Konu 2). Tasarım kaynağı: hardware/enclosure/README.md (depoda: hardware/enclosure/README.md)
- **Dosya:** tümü: `enclosure_base.stl` (depoda: hardware/enclosure/stl/enclosure_base.stl) (imza `f951fcf8`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, taban tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %20 dolgu, destek: Yok (şalter deliği üstü 22 mm köprü)
- **Model:** 204,8 × 138,8 × 44,4 mm, 130,46 cm³, tablaya temas 24069 mm², kapalı tek parça
- **Filament (tahmin):** 110 g, 36,8 m, ≈ 82 TL
- **Montaj malzemesi:** 4 × M3 × 6–8 vida (H05), 4 × M3 × 25 vida (H13), 4 × M3 somun (H03), 4 × M3 pul (H14), 4 × Kablo bağı (H15), 1 × Çift taraflı bant (H10)
- **Durum:** Ölçüm bekliyor. Bekleyen: MOSFET modülü, KCD4 şalter kesiti/derinliği, jak gövdesi, reset butonu derinliği, kablo çapları ölçüldü; UNO Q 1:1 kâğıt çıktıya tutuldu (enclosure README)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: unsupported reach up to 11.0 mm at z = 35.3 (x 154.2..175.8, y -2.4..0.0): a bridge of up to 22 mm or a cantilever; > 10 mm cantilever needs support
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kart 4 ayağa zorlamadan vidalanır, USB-C kesiti fişle hizalı
  - [ ] Şalter kesite oturup tutar; jak fişi dışarıdan girer, jak kablo bağıyla sabit
  - [ ] Kutu ayakları üstünde düz durur, tabanı levhadan ≥ 10 mm yukarıda
  - [ ] PLA basıldıysa: 1 sa çalışmadan sonra kutu içi < 45 °C (PLA ~55 °C'de yumuşar)

### P12: Elektronik kutusu kapağı v2

- **Görevi:** LED matris penceresi, eteği sıçramaya karşı; kablo çentikleri dilli
- **Revizyon:** v2, 1 Ara 2026 (Konu 2). Tasarım kaynağı: hardware/enclosure/README.md (depoda: hardware/enclosure/README.md)
- **Dosya:** tümü: `enclosure_lid.stl` (depoda: hardware/enclosure/stl/enclosure_lid.stl) (imza `b124cdac`)
- **Adet:** 1 · **Malzeme:** PLA (doğal veya şeffaf) · **Yön:** Dosyadaki gibi, üst yüz tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %20 dolgu, destek: Yok
- **Model:** 210,4 × 122,4 × 16,4 mm, 70,93 cm³, tablaya temas 25259 mm², kapalı tek parça
- **Filament (tahmin):** 66 g, 22,0 m, ≈ 49 TL
- **Montaj malzemesi:** 4 × M3 × 10 vida (H04)
- **Durum:** Ölçüm bekliyor. Bekleyen: P11 ile aynı
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kapak kablolar çentikteyken kapanır ve sallanmaz
  - [ ] LED matris durumları pencereden okunur

### P13: AquaSentinel marka plakası

- **Görevi:** Kutunun ön duvarında kabartma yazılı plaka
- **Revizyon:** v2, 1 Ara 2026 (Konu 2). Tasarım kaynağı: hardware/enclosure/README.md (depoda: hardware/enclosure/README.md)
- **Dosya:** tümü: `enclosure_brand_plate.stl` (depoda: hardware/enclosure/stl/enclosure_brand_plate.stl) (imza `70acd3fa`)
- **Adet:** 1 · **Malzeme:** PLA (2 renk) · **Yön:** Düz, yazı yukarı; 3,0 mm'de filament değiştir
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 128,0 × 24,0 × 4,0 mm, 10,03 cm³, tablaya temas 3054 mm², kapalı tek parça
- **Filament (tahmin):** 13 g, 4,4 m, ≈ 10 TL
- **Montaj malzemesi:** 2 × M3 × 8 vida (H02), 2 × M3 somun (H03)
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: 1 thin wall area(s) under 0.8 mm, thinnest 0.79 mm at (-14.4, 1.8, 3.7); slit 0.14 mm wide at (1.2, -6.5, 3.3): prints fused shut (harmless if the two features are meant to merge, otherwise widen it)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Yazı okunur, harf çizgileri kopuk değil
  - [ ] 2 vida kutunun ön duvarındaki deliklere oturur

### P14: Kutu ayağı (12 mm)

- **Görevi:** Kutuyu levhadan 12 mm yükseltir (M3 × 25 içinden geçer)
- **Revizyon:** v2, 1 Ara 2026 (Konu 2). Tasarım kaynağı: hardware/enclosure/README.md (depoda: hardware/enclosure/README.md)
- **Dosya:** tümü: `enclosure_foot.stl` (depoda: hardware/enclosure/stl/enclosure_foot.stl) (imza `2c552417`)
- **Adet:** 4 · **Malzeme:** PLA · **Yön:** Dik
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 10,0 × 10,0 × 12,0 mm, 0,83 cm³, tablaya temas 69 mm², kapalı tek parça
- **Filament (tahmin):** 1 g, 0,4 m, ≈ 1 TL
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] 4 ayak aynı boyda (±0,2 mm), kutu sallanmıyor

### P15: Tepsi köşe tutucusu

- **Görevi:** Hazır tepsiyi delmeden levhada sabit yerde tutar; tepsi kaldırılıp boşaltılabilir
- **Revizyon:** 1 Ara 2026 (Konu 2). Tasarım kaynağı: hardware/assembly/README.md (depoda: hardware/assembly/README.md)
- **Dosya:** tümü: `tray_corner.stl` (depoda: hardware/assembly/stl/tray_corner.stl) (imza `84e4632c`)
- **Adet:** 4 · **Malzeme:** PLA · **Yön:** Dosyadaki gibi, flanş tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 42,0 × 42,0 × 12,0 mm, 5,20 cm³, tablaya temas 1061 mm², kapalı tek parça
- **Filament (tahmin):** 5 g, 1,6 m, ≈ 4 TL
- **Montaj malzemesi:** 3 × M3 × 12 vida (H12), 3 × M3 somun (H03)
- **Durum:** Ölçüm bekliyor. Bekleyen: Gerçek tepsinin dış ölçüsü (assembly README: yer tutucu 475 × 355 × 45)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Tepsi dört tutucunun arasına oturur, kaydırınca oynamaz, düz yukarı kalkar

### P16: Pompa ped yuvası (25 mm yükselti, tepsi içi)

- **Görevi:** tepsi tabanına oturur; altında 4 kaymaz ped yuvası (aynı ped) — tepsi delinmez. İsteğe bağlı 2 × M3 delik taban levhası için
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `pump_seat.stl` (depoda: hardware/parts/stl/pump_seat.stl) (imza `540611e1`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Taban tablada, sütunlar ve köşe direkleri yukarı, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 77,0 × 69,0 × 35,0 mm, 54,40 cm³, tablaya temas 4915 mm², kapalı tek parça
- **Filament (tahmin):** 43 g, 14,3 m, ≈ 32 TL
- **Montaj malzemesi:** 8 × Kauçuk ped (H16)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M03 Pompa kafasının genişliği × yüksekliği × derinliği ve kafanın motor eksenine göre alt kenarı; M04 Pompa hortum giriş/çıkış uçlarının yeri (kafanın hangi yüzünden çıkıyor); M05 Titreşim pedi: çap ve kalınlık (alınacak/kesilecek kauçuk ayak veya EVA)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: unsupported reach up to 5.3 mm at z = 1.3 (x 20.9..31.1, y -17.1..-6.9): a bridge of up to 11 mm or a cantilever; > 10 mm cantilever needs support
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Beşik pedlerin üstünde hiçbir direğe değmeden durur (her yanda ~2,5 mm boşluk); elle sarsınca direğe çarpar ama çıkmaz; dolu tepside yüzmez/kaymaz

### P17: Pompa beşiği (Kamoer NKP-DC-S10)

- **Görevi:** 4 kauçuk ped üstünde, pump_seat içinde serbest (vida yok)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `pump_cradle.stl` (depoda: hardware/parts/stl/pump_cradle.stl) (imza `8cec0978`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Plaka tablada, destek yok; V yüzeyleri 45°
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 60,0 × 52,0 × 28,0 mm, 23,62 cm³, tablaya temas 2456 mm², kapalı tek parça
- **Filament (tahmin):** 19 g, 6,4 m, ≈ 14 TL
- **Montaj malzemesi:** 2 × Kablo bağı (H15)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M01 Pompa motor gövdesinin çapı (silindir kısmı); M02 Pompa motor gövdesinin boyu (kafanın arka yüzünden motor arka kapağına); M03 Pompa kafasının genişliği × yüksekliği × derinliği ve kafanın motor eksenine göre alt kenarı; M05 Titreşim pedi: çap ve kalınlık (alınacak/kesilecek kauçuk ayak veya EVA)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: unsupported reach up to 5.3 mm at z = 1.3 (x 16.9..27.1, y -23.1..-12.9): a bridge of up to 11 mm or a cantilever; > 10 mm cantilever needs support
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Motor iki V'ye de oturur, kafa ön V'ye dayanır, kafa alt kenarı plakaya ≥ 3 mm boşlukla kalır, pompa çalışırken beşik devrilmez/yürümez

### P18: Modüler valf tabanı (M3 ızgara, 20 mm bacak)

- **Görevi:** tepsi içinde 4 bacak üstünde (bacak altında kaymaz ped yuvası)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `valve_base.stl` (depoda: hardware/parts/stl/valve_base.stl) (imza `4e2f65ce`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Ters basılır (plaka yüzü tablada, bacaklar yukarı); somun yuvaları üstte açık, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 64,0 × 44,0 × 25,0 mm, 21,78 cm³, tablaya temas 2667 mm², kapalı tek parça
- **Filament (tahmin):** 18 g, 5,9 m, ≈ 13 TL
- **Montaj malzemesi:** 4 × Kauçuk ped (H16)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M05 Titreşim pedi: çap ve kalınlık (alınacak/kesilecek kauçuk ayak veya EVA)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] M3 somun yuvaya elle oturur ve dönmez; adaptör vidası sıkılınca somun düşmez

### P19: Valf adaptörü: V-blok (yuvarlak gövde Ø10–32)

- **Görevi:** valve_base üstüne 2 × M3 (oluklu, ±5 mm kaydırılabilir)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `valve_v_adapter.stl` (depoda: hardware/parts/stl/valve_v_adapter.stl) (imza `251f8832`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Plaka tablada, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 40,0 × 40,0 × 18,5 mm, 11,21 cm³, tablaya temas 1514 mm², kapalı tek parça
- **Filament (tahmin):** 10 g, 3,2 m, ≈ 7 TL
- **Montaj malzemesi:** 2 × M3 × 10 vida (H04), 2 × M3 somun (H03), 2 × Kablo bağı (H15)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M06 Valf gövdesi: genişlik/çap, boy, port ekseni yüksekliği, kendi montaj delikleri var mı
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: top_glass and clamp_d4 overlap by 64.00 mm3 (0.10 mm deep): the glass is thicker than its seat, so it, not the plastic, takes the clamp/screw load; top_glass and clamp_d5 overlap by 64.00 mm3 (0.10 mm deep): the glass is thicker than its seat, so it, not the plastic, takes the clamp/screw load; routing: 33_cables passes through 31_probe (59 mm3, x 138..142, y 77..81, z 97..102): fine at a port, opening or in the water; otherwise re-route; routing: 32_tubing passes through 30_glands (55 mm3, x 107..255, y 76..82, z 84..90): fine at a port, opening or in the water; otherwise re-route; routing: 32_tubing passes through 25_valve (6 mm3, x 390..436, y 205..210, z 46..51): fine at a port, opening or in the water; otherwise re-route; routing: 32_tubing passes through 16_flow_cell (1 mm3, x 147..248, y 248..251, z 16..18): fine at a port, opening or in the water; otherwise re-route; 31_probe and 30_glands: only 0.19 mm apart (not meant to touch; want >= 0.2 mm); 30_glands and 29_waste: only 0.06 mm apart (not meant to touch; want >= 0.2 mm); 30_glands and 27_sample: only 0.06 mm apart (not meant to touch; want >= 0.2 mm); 18_clamp and 17_slides: only 0.10 mm apart (not meant to touch; want >= 0.2 mm)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Valf gövdesi iki V'ye oturur, kablo bağıyla sallanmaz; portlar adaptörden taşar

### P20: Valf adaptörü: düz plaka + kablo bağı (köşeli gövde)

- **Görevi:** valve_base üstüne 2 × M3 — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `valve_strap_adapter.stl` (depoda: hardware/parts/stl/valve_strap_adapter.stl) (imza `15ac6f11`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Plaka tablada, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 40,0 × 40,0 × 6,0 mm, 4,71 cm³, tablaya temas 1458 mm², kapalı tek parça
- **Filament (tahmin):** 5 g, 1,5 m, ≈ 3 TL
- **Montaj malzemesi:** 2 × M3 × 8 vida (H02), 2 × M3 somun (H03), 2 × Kablo bağı (H15)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M06 Valf gövdesi: genişlik/çap, boy, port ekseni yüksekliği, kendi montaj delikleri var mı
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Köşeli gövde raylar arasında kare durur

### P21: Hortum klipsi, tekli (3 × 5 mm silikon)

- **Görevi:** taban levhasına / yükseltiye 2 × M3 (veya çift taraflı bant)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tube_clip_1.stl` (depoda: hardware/parts/stl/tube_clip_1.stl) (imza `1f5416f2`)
- **Adet:** 6 · **Malzeme:** PLA · **Yön:** Hortum ekseni dik basılır (halka katman katman değil, katman içinde; kırılma riski düşük, denenmedi)
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 10,6 × 24,8 × 8,0 mm, 0,79 cm³, tablaya temas 105 mm², kapalı tek parça
- **Filament (tahmin):** 1 g, 0,3 m, ≈ 1 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M07 Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: slit 0.12 mm wide at (2.2, 2.4, 2.7): prints fused shut (harmless if the two features are meant to merge, otherwise widen it)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] 5 mm hortum parmakla takılır, kendi ağırlığıyla düşmez, hortum ezilmez (akış darbesi değişmez)

### P22: Hortum klipsi, üçlü tarak

- **Görevi:** taban levhasına 2 × M3
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tube_clip_3.stl` (depoda: hardware/parts/stl/tube_clip_3.stl) (imza `784143a4`)
- **Adet:** 2 · **Malzeme:** PLA · **Yön:** Hortum ekseni dik basılır (halka katman katman değil, katman içinde; kırılma riski düşük, denenmedi)
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 10,6 × 45,4 × 8,0 mm, 1,77 cm³, tablaya temas 228 mm², kapalı tek parça
- **Filament (tahmin):** 2 g, 0,8 m, ≈ 2 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M07 Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: slit 0.12 mm wide at (2.2, 12.7, 2.7): prints fused shut (harmless if the two features are meant to merge, otherwise widen it)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Üç hortum yan yana, birbirine değmeden

### P23: Hortum klipsi, tepsi kenarına geçmeli

- **Görevi:** tepsi duvarının üst kenarına bastırılarak takılır (delik yok)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tube_clip_edge.stl` (depoda: hardware/parts/stl/tube_clip_edge.stl) (imza `42413e84`)
- **Adet:** 4 · **Malzeme:** PLA · **Yön:** Profil dik basılır
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 14,5 × 13,9 × 8,0 mm, 0,79 cm³, tablaya temas 99 mm², kapalı tek parça
- **Filament (tahmin):** 1 g, 0,3 m, ≈ 1 TL
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M07 Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap); M08 Damlama tepsisinin kenar (duvar) kalınlığı, klipsin takılacağı yerde
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: slit 0.12 mm wide at (3.6, 0.6, 5.3): prints fused shut (harmless if the two features are meant to merge, otherwise widen it)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kenara sıkı oturur, hortum dışarıdan geçer, elle çekince kaymaz

### P24: Numune / atık kabı yuvası (bilezik)

- **Görevi:** tepsi tabanı veya taban levhası; 3 × M3 kulak isteğe bağlı
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `container_collar.stl` (depoda: hardware/parts/stl/container_collar.stl) (imza `4e7d2782`)
- **Adet:** 2 · **Malzeme:** PLA · **Yön:** Tablada, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %30 dolgu, destek: Yok
- **Model:** 103,1 × 106,8 × 14,0 mm, 10,60 cm³, tablaya temas 915 mm², kapalı tek parça
- **Filament (tahmin):** 11 g, 3,5 m, ≈ 8 TL
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M09 Numune ve atık kabı: dış çap (yuvarlak) ya da dış en × boy (köşeli), dip kısmında
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kap bileziğe zorlamadan girer ve dik çıkar; yanlara 1 mm'den fazla oynamaz

### P25: Kapak hortum geçişi (havalandırma delikli)

- **Görevi:** kapakta Ø10 mm delik; flanş kapağın üstünde
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `lid_tube_gland.stl` (depoda: hardware/parts/stl/lid_tube_gland.stl) (imza `8a363f8c`)
- **Adet:** 2 · **Malzeme:** PLA · **Yön:** Flanş tablada, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 20,0 × 20,0 × 6,1 mm, 0,87 cm³, tablaya temas 289 mm², kapalı tek parça
- **Filament (tahmin):** 1 g, 0,4 m, ≈ 1 TL
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M07 Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap); M10 Kap kapağının et kalınlığı (delinecek yerde)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kapağa tık diye oturur; hortum elle kaydırılır ama kendi kendine kaymaz; havalandırma deliği açık

### P26: DS18B20 prob tutucu (kapak geçişi, M3 sıkma vidalı)

- **Görevi:** numune kabı kapağında Ø10 mm delik
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `probe_lid_gland.stl` (depoda: hardware/parts/stl/probe_lid_gland.stl) (imza `c9937e31`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Flanş tablada, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 20,0 × 20,0 × 10,7 mm, 1,97 cm³, tablaya temas 279 mm², kapalı tek parça
- **Filament (tahmin):** 3 g, 0,9 m, ≈ 2 TL
- **Montaj malzemesi:** 1 × M3 × 8 vida (H02), 1 × M3 somun (H03)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M10 Kap kapağının et kalınlığı (delinecek yerde); M12 DS18B20 prob kılıfı çapı (satıcı 6 × 30 mm diyor)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: 4 thin skin area(s) under 0.6 mm, thinnest 0.55 mm at (4.8, 1.6, 0.0)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Prob istenen derinlikte sıkma vidasıyla durur; vida kabloyu değil çelik kılıfı sıkar

### P27: DS18B20 prob tutucu (kapaksız kap kenarı klipsi)

- **Görevi:** kap ağzına geçer — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `probe_rim_clip.stl` (depoda: hardware/parts/stl/probe_rim_clip.stl) (imza `8426580d`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Kanca yukarı, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 14,0 × 19,7 × 17,0 mm, 2,49 cm³, tablaya temas 126 mm², kapalı tek parça
- **Filament (tahmin):** 3 g, 1,1 m, ≈ 2 TL
- **Montaj malzemesi:** 1 × M3 × 10 vida (H04), 1 × M3 somun (H03)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M11 Kap ağzı kenarının et kalınlığı (kapaksız kullanımda prob klipsi için); M12 DS18B20 prob kılıfı çapı (satıcı 6 × 30 mm diyor)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok; uyarılar: slit 0.06 mm wide at (-3.9, 2.8, 5.7): prints fused shut (harmless if the two features are meant to merge, otherwise widen it)
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Prob suyun içinde, kap dibine değmeden durur

### P28: ESP32-CAM OV5640 adaptörü (kamera tutucu plakasına)

- **Görevi:** camera-holder taşıyıcı plakasının ÜSTÜ; 2–4 × M3, oluklar ±5 mm
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `esp32cam_adapter.stl` (depoda: hardware/parts/stl/esp32cam_adapter.stl) (imza `ccea1639`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Plaka tablada; raylardaki oluk 0,8 mm çıkıntı, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 50,0 × 42,0 × 14,4 mm, 7,54 cm³, tablaya temas 1582 mm², kapalı tek parça
- **Filament (tahmin):** 10 g, 3,3 m, ≈ 7 TL
- **Montaj malzemesi:** 4 × M3 × 10 vida (H04), 4 × M3 somun (H03), 1 × Kablo bağı (H15)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M13 ESP32-CAM kartı en × boy × PCB kalınlığı (Ai-Thinker: 27 × 40,5 mm); M14 ESP32-CAM: PCB ön yüzünden lens ön yüzüne yükseklik ve en alçak bileşen; lens merkezinin kartın kısa kenarına ve uzun kenarına uzaklığı; M15 ESP32-CAM: PCB kenarından ilk lehim noktasına / bileşene mesafe (raylar kenardan ne kadar tutabilir)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kart raylara kayarak girer, lehimlere/bileşenlere değmez, lens plakanın penceresinden bakar ve görüntüde hazne ortalanır

### P29: Tablet rafı ayağı: foot (20 mm)

- **Görevi:** üst üste geçmeli; ayak taban levhasına 2 × M3 — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tablet_leg_foot.stl` (depoda: hardware/parts/stl/tablet_leg_foot.stl) (imza `68ef0642`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dik, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 34,0 × 34,0 × 26,0 mm, 10,07 cm³, tablaya temas 1124 mm², kapalı tek parça
- **Filament (tahmin):** 7 g, 2,5 m, ≈ 6 TL
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### P30: Tablet rafı ayağı: spacer (40 mm)

- **Görevi:** üst üste geçmeli — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tablet_leg_spacer_40.stl` (depoda: hardware/parts/stl/tablet_leg_spacer_40.stl) (imza `92895bbf`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dik, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 18,0 × 18,0 × 46,0 mm, 12,90 cm³, tablaya temas 255 mm², kapalı tek parça
- **Filament (tahmin):** 9 g, 2,9 m, ≈ 7 TL
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### P31: Tablet rafı ayağı: spacer (20 mm)

- **Görevi:** üst üste geçmeli — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tablet_leg_spacer_20.stl` (depoda: hardware/parts/stl/tablet_leg_spacer_20.stl) (imza `af4ef967`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dik, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 18,0 × 18,0 × 26,0 mm, 6,42 cm³, tablaya temas 255 mm², kapalı tek parça
- **Filament (tahmin):** 5 g, 1,6 m, ≈ 3 TL
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### P32: Tablet rafı ayağı: spacer (10 mm)

- **Görevi:** üst üste geçmeli — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tablet_leg_spacer_10.stl` (depoda: hardware/parts/stl/tablet_leg_spacer_10.stl) (imza `022c5a3f`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dik, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 18,0 × 18,0 × 16,0 mm, 3,18 cm³, tablaya temas 255 mm², kapalı tek parça
- **Filament (tahmin):** 3 g, 0,9 m, ≈ 2 TL
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### P33: Tablet rafı ayağı: top (10 mm)

- **Görevi:** üst üste geçmeli — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tablet_leg_top.stl` (depoda: hardware/parts/stl/tablet_leg_top.stl) (imza `2ff2d4f7`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Dik, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %40 dolgu, destek: Yok
- **Model:** 40,0 × 40,0 × 35,0 mm, 24,98 cm³, tablaya temas 255 mm², kapalı tek parça
- **Filament (tahmin):** 16 g, 5,5 m, ≈ 12 TL
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M18 Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### P34: Tablet konum durdurucu (L)

- **Görevi:** raf levhasına M3 (oluklu) — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `tablet_stop.stl` (depoda: hardware/parts/stl/tablet_stop.stl) (imza `6ea6059a`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 50,0 × 50,0 × 9,0 mm, 4,62 cm³, tablaya temas 956 mm², kapalı tek parça
- **Filament (tahmin):** 6 g, 2,0 m, ≈ 4 TL
- **Montaj malzemesi:** 2 × M3 × 12 vida (H12), 2 × M3 somun (H03)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M16 Tablet: en × boy × kalınlık, arka kamera lensinin iki kenara uzaklığı, kamera çıkıntısı
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Tablet iki durdurucuya dayandığında lens raf deliğinin ortasında

### P35: LED panel köşe yuvası

- **Görevi:** taban levhasına 2 × M3; iç köşesi panelin köşesine, ölçülen panele göre yerleştirilir
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `led_corner.stl` (depoda: hardware/parts/stl/led_corner.stl) (imza `020e70d3`)
- **Adet:** 4 · **Malzeme:** PLA · **Yön:** Tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 45,0 × 45,0 × 7,0 mm, 2,04 cm³, tablaya temas 428 mm², kapalı tek parça
- **Filament (tahmin):** 3 g, 0,9 m, ≈ 2 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M19 LED kopya (tracing) paneli: dış en × boy × kalınlık, USB kablosunun çıktığı kenar
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Panel 4 köşe arasında ≤ 1 mm oynar; USB kablosu köşelere takılmaz

### P36: Difüzör çerçevesi (aydınger/yağlı kâğıt)

- **Görevi:** LED panelin üstü, kamera tutucu tabanının altı; pencere optik eksende
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `diffuser_frame.stl` (depoda: hardware/parts/stl/diffuser_frame.stl) (imza `cd25a54b`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Tablada, 0,2 mm katman
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 128,0 × 102,0 × 1,2 mm, 12,81 cm³, tablaya temas 10672 mm², kapalı tek parça
- **Filament (tahmin):** 17 g, 5,6 m, ≈ 12 TL
- **Montaj malzemesi:** 1 × Aydınger / yağlı kâğıt (H18), 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kâğıt düz durur; kamerada panelin LED noktaları görünmez

### P37: Işık kabini üst köşe açısı (3 yönlü, dıştan)

- **Görevi:** kabin üst köşelerinin dışı
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `cab_corner_top.stl` (depoda: hardware/parts/stl/cab_corner_top.stl) (imza `788911bd`)
- **Adet:** 4 · **Malzeme:** PLA · **Yön:** Üst yüz tablada, duvarlar dik, destek yok
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 20,0 × 20,0 × 20,0 mm, 2,11 cm³, tablaya temas 391 mm², kapalı tek parça
- **Filament (tahmin):** 3 g, 0,9 m, ≈ 2 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M18 Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Köşe 90°, kenarlardan ışık sızmaz

### P38: Işık kabini dikey kenar açısı (dıştan, 40 mm)

- **Görevi:** her dikey kenara 2 adet (alt ve orta)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `cab_edge_clip.stl` (depoda: hardware/parts/stl/cab_edge_clip.stl) (imza `17b01a5d`)
- **Adet:** 8 · **Malzeme:** PLA · **Yön:** Profil tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 20,0 × 20,0 × 40,0 mm, 2,97 cm³, tablaya temas 76 mm², kapalı tek parça
- **Filament (tahmin):** 4 g, 1,3 m, ≈ 3 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M18 Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kenar 90°

### P39: Işık kabini konum ayağı (kabin üstten geçer)

- **Görevi:** taban levhasına / tepsiye (bant); kabin iç köşesi bunun dışına oturur
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `cab_foot.stl` (depoda: hardware/parts/stl/cab_foot.stl) (imza `34ef1264`)
- **Adet:** 4 · **Malzeme:** PLA · **Yön:** Tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 40,0 × 40,0 × 6,0 mm, 1,67 cm³, tablaya temas 398 mm², kapalı tek parça
- **Filament (tahmin):** 2 g, 0,7 m, ≈ 2 TL
- **Montaj malzemesi:** 1 × Çift taraflı bant (H10)
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M19 LED kopya (tracing) paneli: dış en × boy × kalınlık, USB kablosunun çıktığı kenar
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Kabin kaldırılıp konunca aynı yere oturur

### P40: Işık kabini hortum/kablo geçişi

- **Görevi:** arka levhanın alt kenarında 46 × 20 mm çentik
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `cab_grommet.stl` (depoda: hardware/parts/stl/cab_grommet.stl) (imza `eded8ca8`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Dış flanş tablada
- **Ayarlar:** katman 0,20 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 58,0 × 26,0 × 7,0 mm, 6,21 cm³, tablaya temas 1326 mm², kapalı tek parça
- **Filament (tahmin):** 8 g, 2,7 m, ≈ 6 TL
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M07 Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap); M18 Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha)
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] 3 hortum + kamera kablosu sökülmeden geçer, kabin içinden bakınca ışık sızmaz

### P41: Ölçek referansı (4 mm hücre yerine)

- **Görevi:** kamera tutucu tabanındaki hücre durdurucularının arasına (hücre çıkarılınca)
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `scale_target_d4.stl` (depoda: hardware/parts/stl/scale_target_d4.stl) (imza `15796aac`)
- **Adet:** 1 · **Malzeme:** PLA · **Yön:** Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar
- **Ayarlar:** katman 0,14 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 81,4 × 31,4 × 4,0 mm, 6,53 cm³, tablaya temas 2520 mm², kapalı tek parça
- **Filament (tahmin):** 9 g, 2,9 m, ≈ 6 TL
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M21 Lam (cam) kalınlığı: alt ve üst lam
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Delik merkezleri arası kumpasla 40,0 ± 0,1 mm ve 10,0 ± 0,1 mm; durdurucular arasında oynamadan durur

### P42: Alternatif akış hücresi, hazır M5 bağlantılı (4 mm)

- **Görevi:** kamera tutucu tabanında v2 hücreyle aynı yer; v2 kelepçesi ve camları aynen — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `flow_cell_alt_d4.stl` (depoda: hardware/parts/stl/flow_cell_alt_d4.stl) (imza `5f0b8f2c`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** v2 gibi alt yüz tablada; dikey soketler destek istemez
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 109,4 × 49,4 × 12,0 mm, 13,01 cm³, tablaya temas 2334 mm², kapalı tek parça
- **Filament (tahmin):** 17 g, 5,7 m, ≈ 13 TL
- **Montaj malzemesi:** 2 × M5 plastik hortum bağlantısı + O-ring (H17), 4 × M3 × 8 vida (H02), 4 × M3 somun (H03)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M20 Hazır M5 hortum bağlantısı (plastik, 3 mm hortum ucu): diş boyu, altıgen anahtar ağzı, toplam boy; ya da yapıştırılacak düz bağlantının gövde çapı
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] v2 hücreyle aynı sızdırmazlık ve 48 sa testleri + bağlantı 5 dk 20 cm su sütununda sızdırmaz

### P43: Alternatif akış hücresi, hazır M5 bağlantılı (5 mm)

- **Görevi:** kamera tutucu tabanında v2 hücreyle aynı yer; v2 kelepçesi ve camları aynen — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `flow_cell_alt_d5.stl` (depoda: hardware/parts/stl/flow_cell_alt_d5.stl) (imza `3ab6182f`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** v2 gibi alt yüz tablada; dikey soketler destek istemez
- **Ayarlar:** katman 0,20 mm, 4 duvar, %100 dolgu, destek: Yok
- **Model:** 109,4 × 49,4 × 12,0 mm, 15,06 cm³, tablaya temas 2334 mm², kapalı tek parça
- **Filament (tahmin):** 20 g, 6,6 m, ≈ 15 TL
- **Montaj malzemesi:** 2 × M5 plastik hortum bağlantısı + O-ring (H17), 4 × M3 × 8 vida (H02), 4 × M3 somun (H03)
- **Durum:** Ölçüm bekliyor. Bekleyen: Ölçümler: M20 Hazır M5 hortum bağlantısı (plastik, 3 mm hortum ucu): diş boyu, altıgen anahtar ağzı, toplam boy; ya da yapıştırılacak düz bağlantının gövde çapı
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PETG (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] v2 hücreyle aynı sızdırmazlık ve 48 sa testleri + bağlantı 5 dk 20 cm su sütununda sızdırmaz

### P44: Ölçek referansı (5 mm hücre yerine)

- **Görevi:** kamera tutucu tabanındaki hücre durdurucularının arasına (hücre çıkarılınca) — alternatif
- **Revizyon:** r1, 1 Ara 2026 (Konu 1). Tasarım kaynağı: hardware/parts/PARCALAR.md (depoda: hardware/parts/PARCALAR.md)
- **Dosya:** tümü: `scale_target_d5.stl` (depoda: hardware/parts/stl/scale_target_d5.stl) (imza `c8900f9d`)
- **Adet:** 0, yalnızca gerekirse · **Malzeme:** PLA · **Yön:** Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar
- **Ayarlar:** katman 0,14 mm, 3 duvar, %100 dolgu, destek: Yok
- **Model:** 81,4 × 31,4 × 4,6 mm, 7,32 cm³, tablaya temas 2520 mm², kapalı tek parça
- **Filament (tahmin):** 10 g, 3,2 m, ≈ 7 TL
- **Durum:** Baskıya hazır (deneme). Bekleyen: Önce 1 adet basılır, sonra kabul ölçütü. Ölçümler: M21 Lam (cam) kalınlığı: alt ve üst lam
- **Konu 3 denetimi** (REPORT.md (depoda: hardware/audit/REPORT.md)): Konu 3'ün önerdiği malzeme PLA (karar: PLA, §4); bloklayıcı yok
- **Fiziksel kabul kriterleri** (hiçbiri henüz denenmedi):
  - [ ] Delik merkezleri arası kumpasla 40,0 ± 0,1 mm ve 10,0 ± 0,1 mm; durdurucular arasında oynamadan durur

### X01: Akış hücresi v1 (yapıştırma üst cam)

- **Görevi:** Üst cam sökülemez; v2 (P05) yerine geçti
- **Revizyon:** v1, Kas 2026. Tasarım kaynağı: hardware/flow-cell/README.md (depoda: hardware/flow-cell/README.md)
- **Dosya:** 3,5 mm: `flow_cell_d3.5.stl` (depoda: hardware/flow-cell/stl/flow_cell_d3.5.stl) (imza `e56fbecf`); 4 mm: `flow_cell_d4.stl` (depoda: hardware/flow-cell/stl/flow_cell_d4.stl) (imza `5cf68896`); 5 mm: `flow_cell_d5.stl` (depoda: hardware/flow-cell/stl/flow_cell_d5.stl) (imza `3a477e6c`)
- **Durum:** Basılmaz (eski). Basmayın

## 3. Montaj malzemesi (bir tam cihaz)

Numuneler (P01–P04) aynı vida ve somunları ödünç kullanır, alternatifler (adet 0) sayılmaz. Tepsinin içinde duran parçalar (LED köşeleri, kabin ayakları, hortum klipsleri) vidalanmaz, bantlanır: tepsi delinmez. Kabin açıları bant yerine M3 ile de bağlanabilir (hardware/parts/PARCALAR.md).

| No | Malzeme | Özellik | Adet | Kullanıldığı parçalar | Kaynak | Not |
|---|---|---|---|---|---|---|
| H01 | Cam lam | 75 × 25 veya 76 × 26 mm, 1,0–1,2 mm kalın | 2 | P05 ×2 | BOM #27 | Kumpasla ölçün: dosya seti buna göre seçilir (mekanik-denetim 2.1) |
| H02 | M3 × 8 vida | ISO 4762 / DIN 912 imbus veya DIN 7985 yıldız, paslanmaz tercih | 8 | P06 ×4, P10, P13 ×2, P26 | BOM #21 |  |
| H03 | M3 somun | ISO 4032 / DIN 934, 5,5 mm anahtar ağzı, 2,4 mm | 30 | P06 ×4, P10, P11 ×4, P13 ×2, P15 ×12, P19 ×2, P26, P28 ×4 | BOM #21 | Altıgen yuvalar 5,9 mm |
| H04 | M3 × 10 vida | ISO 4762 / DIN 7985 | 10 | P12 ×4, P19 ×2, P28 ×4 | BOM #21 |  |
| H05 | M3 × 6–8 vida | UNO Q'yu 8 mm ayaklara bağlar (2,6 mm delik, sac vidası da olur) | 4 | P11 ×4 | BOM #21 |  |
| H06 | Silikon conta | 0,8 mm silikon kordon **veya** kürlenmiş akvaryum silikonu boncuğu | 1 | P05 | BOM #25 | 1 mm kordon kullanmayın (%50 ezilme) |
| H07 | Elek (mesh) | Naylon veya paslanmaz, ~200 µm göz | 2 | P05 ×2 | BOM #26 | Hücre başına 2 şerit, 17,7 × 4,0 mm (4 mm hücre) |
| H08 | Silikon hortum | Gıdaya uygun, 3 mm iç × 5 mm dış | 1 | P05 | BOM #23 |  |
| H09 | Akvaryum silikonu | %100 silikon, küf önleyici katkısız | 1 | P05 | BOM #25 | Alt camı yapıştırma; tam kürlenmeden Daphnia ile temas yok |
| H10 | Çift taraflı bant | Köpüksüz ince bant | 31 | P09, P11, P21 ×6, P22 ×2, P35 ×4, P36, P37 ×4, P38 ×8, P39 ×4 | elde | Breadboard ve MOSFET modülleri, tutucu tabanı LED panele |
| H11 | LED panel | A5 USB ışık masası (kendi USB adaptöründe) | - | - | BOM #22 | Dış ölçüsü bilinmiyor: görsellerde yer tutucu |
| H12 | M3 × 12 vida | Tepsi köşe tutucusu (P15: 3 mm flanş + 5 mm levha + somun için 10 mm yetmez); tablet durdurucu (yalnızca tablet seçeneği) | 12 | P15 ×12 | BOM #21 |  |
| H13 | M3 × 25 vida | Kutu kulağı → ayak → taban levhası | 4 | P11 ×4 | BOM #21 | 4 mm kulak + 12 mm ayak + 5 mm levha + pul + somun ≈ 24 mm: M3 × 20 yetmez (Konu 4 denetimi) |
| H14 | M3 pul | M3 × 25'lerin altında, levhanın altında somunla | 4 | P11 ×4 | BOM #21 |  |
| H15 | Kablo bağı | ≤ 4 mm genişlik | 9 | P11 ×4, P17 ×2, P19 ×2, P28 | elde | Pompa motoru, valf, ESP32-CAM kartı, kutudaki jak |
| H16 | Kauçuk ped | Ø10 × 3 mm kauçuk ayak veya EVA (ölçü M05) | 12 | P16 ×8, P18 ×4 | elde / kesilecek | Pompa titreşim izolasyonu ve kaymaz ayaklar |
| H17 | M5 plastik hortum bağlantısı + O-ring | 3 mm hortum ucu, PP/PE (pirinç değil) | - | - | yok, onaylı alım | Yalnızca alternatif hücre (P42/P43) seçilirse |
| H18 | Aydınger / yağlı kâğıt | 1–2 kat | 1 | P36 | elde | Difüzör |

## 4. Filament ve maliyet

Karar (1 Ara 2026): bütün parçalar **PLA** ile basılır, elde PETG yok. Fiyat referansı BOM #16 (PETG), 743,79 TL/kg: PLA'nın fiyatı depoda olmadığı için aynı TL/kg ile gösterildi (gerçek ek harcama yok). Tahmine %5 etek/brim payı dahil, dolgu ve duvar sayısı parça başına kayıtlıdır; son satır ayrıca %30 yeniden baskı payı ekler.

| Grup | Parçalar | PLA (g) | Metre | TL |
|---|---|---|---|---|
| Akış hücresi v2: numuneler | P01, P02, P03, P04 | 7 | 2,2 | 5 |
| Akış hücresi v2 | P05, P06 | 20 | 6,8 | 15 |
| Kamera tutucu | P09, P10, P28 | 106 | 35,6 | 79 |
| Elektronik kutusu | P11, P12, P13, P14 | 193 | 64,7 | 144 |
| Tepsi ve taban | P15 | 19 | 6,3 | 14 |
| Pompa | P16, P17 | 62 | 20,8 | 46 |
| Valf | P18, P19 | 27 | 9,1 | 20 |
| Hortum düzeni | P21, P22, P23 | 15 | 5,0 | 11 |
| Kaplar ve prob | P24, P25, P26 | 26 | 8,7 | 19 |
| Işık: LED ve kabin | P35, P36, P37, P38, P39, P40 | 86 | 28,8 | 64 |
| Kalibrasyon | P41 | 9 | 2,9 | 6 |
| **Toplam** | | **570** | **190,9** | **424** |
| Yeniden baskı payıyla (×1,30) | | 740 | 248,2 | 551 |

Alternatifler (P07, P08, P20, P27, P29, P30, P31, P32, P33, P34, P42, P43, P44) basılırsa: +120 g.

Sonuç: bir tam cihaz yeniden baskı payıyla ≈ 740 g PLA, tek 1 kg makaranın altında: **filament satın almak gerekmiyor**. Önce ekipteki makarada bu kadar filament kaldığını tartarak kontrol edin. PETG yalnızca PLA hücre numunesi 48 sa testinde sızdırırsa veya PLA kutu içi ısınma testinde 45 °C'yi geçerse düşünülür (Konu 3 ıslak bölge ve kutu için PETG öneriyor); o zaman da önce onay alın.
