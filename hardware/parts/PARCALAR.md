# Parça listesi (otomatik üretildi: `python hardware/parts/parts.py`)

**Hiçbiri basılıp denenmedi.** `olcum-bekliyor`: gerçek ölçü alınmadan seri basılmaz (yer tutucu ölçüyle basılan tek bir deneme parçası ölçüyü doğrulamak için kullanılabilir). `numune-basilabilir`: geometri açık bir ölçüme bağlı değil, önce **bir adet** basılıp kabul ölçütüne bakılır. Gram: %100 dolu PLA üst sınırı (yoğunluk 1.24 g/cm³); 3 duvar + %20 dolguyla gerçek tüketim küçük parçalarda bunun ~%60–80'i.

| # | Dosya (`stl/`) | Görev | Adet | Malzeme | Durum | Ölçümler | g/adet | Kurulu ölçü (mm) |
|---|---|---|---|---|---|---|---|---|
| 1 | `pump_cradle.stl` (r1) | Pompa beşiği (Kamoer NKP-DC-S10) | 1 | PLA | olcum-bekliyor | M01, M02, M03, M05 | 29.3 | 60 × 52 × 28 |
| 2 | `pump_seat.stl` (r1) | Pompa ped yuvası (25 mm yükselti, tepsi içi) | 1 | PLA | olcum-bekliyor | M03, M04, M05 | 67.5 | 77 × 69 × 35 |
| 3 | `valve_base.stl` (r1) | Modüler valf tabanı (M3 ızgara, 20 mm bacak) | 1 | PLA | numune-basilabilir | M05 | 27.0 | 64 × 44 × 25 |
| 4 | `valve_v_adapter.stl` (r1) | Valf adaptörü: V-blok (yuvarlak gövde Ø10–32) | 1 | PLA | olcum-bekliyor | M06 | 13.9 | 40 × 40 × 18.5 |
| 5 | `valve_strap_adapter.stl` (r1) | Valf adaptörü: düz plaka + kablo bağı (köşeli gövde) | 1 | PLA | olcum-bekliyor | M06 | 5.8 | 40 × 40 × 6 |
| 6 | `tube_clip_1.stl` (r1) | Hortum klipsi, tekli (3 × 5 mm silikon) | 6 | PLA | numune-basilabilir | M07 | 1.0 | 8 × 24.8 × 10.6 |
| 7 | `tube_clip_3.stl` (r1) | Hortum klipsi, üçlü tarak | 2 | PLA | numune-basilabilir | M07 | 2.2 | 8 × 45.4 × 10.6 |
| 8 | `tube_clip_edge.stl` (r1) | Hortum klipsi, tepsi kenarına geçmeli | 4 | PLA | olcum-bekliyor | M07, M08 | 1.0 | 8 × 13.9 × 14.5 |
| 9 | `container_collar.stl` (r1) | Numune / atık kabı yuvası (bilezik) | 2 | PLA | olcum-bekliyor | M09 | 13.1 | 103.1 × 106.8 × 14 |
| 10 | `lid_tube_gland.stl` (r1) | Kapak hortum geçişi (havalandırma delikli) | 2 | PLA | olcum-bekliyor | M07, M10 | 1.1 | 20 × 20 × 6.1 |
| 11 | `probe_lid_gland.stl` (r1) | DS18B20 prob tutucu (kapak geçişi, M3 sıkma vidalı) | 1 | PLA | olcum-bekliyor | M10, M12 | 2.4 | 20 × 20 × 10.7 |
| 12 | `probe_rim_clip.stl` (r1) | DS18B20 prob tutucu (kapaksız kap kenarı klipsi) | 1 | PLA | olcum-bekliyor | M11, M12 | 3.1 | 14 × 19.7 × 17 |
| 13 | `esp32cam_adapter.stl` (r1) | ESP32-CAM OV5640 adaptörü (kamera tutucu plakasına) | 1 | PLA | olcum-bekliyor | M13, M14, M15 | 9.4 | 50 × 42 × 14.4 |
| 14 | `tablet_leg_foot.stl` (r1) | Tablet rafı ayağı: foot (20 mm) | 4 | PLA | numune-basilabilir | - | 12.5 | 34 × 34 × 26 |
| 15 | `tablet_leg_spacer_40.stl` (r1) | Tablet rafı ayağı: spacer (40 mm) | 4 | PLA | numune-basilabilir | - | 16.0 | 18 × 18 × 46 |
| 16 | `tablet_leg_spacer_20.stl` (r1) | Tablet rafı ayağı: spacer (20 mm) | 4 | PLA | numune-basilabilir | - | 8.0 | 18 × 18 × 26 |
| 17 | `tablet_leg_spacer_10.stl` (r1) | Tablet rafı ayağı: spacer (10 mm) | 4 | PLA | numune-basilabilir | - | 3.9 | 18 × 18 × 16 |
| 18 | `tablet_leg_top.stl` (r1) | Tablet rafı ayağı: top (10 mm) | 4 | PLA | olcum-bekliyor | M18 | 31.0 | 40 × 40 × 35 |
| 19 | `tablet_stop.stl` (r1) | Tablet konum durdurucu (L) | 2 | PLA | olcum-bekliyor | M16 | 5.7 | 50 × 50 × 9 |
| 20 | `led_corner.stl` (r1) | LED panel köşe yuvası | 4 | PLA | numune-basilabilir | M19 | 2.5 | 45 × 45 × 7 |
| 21 | `diffuser_frame.stl` (r1) | Difüzör çerçevesi (aydınger/yağlı kâğıt) | 1 | PLA | numune-basilabilir | - | 15.9 | 128 × 102 × 1.2 |
| 22 | `cab_corner_top.stl` (r1) | Işık kabini üst köşe açısı (3 yönlü, dıştan) | 4 | PLA | numune-basilabilir | M18 | 2.6 | 20 × 20 × 20 |
| 23 | `cab_edge_clip.stl` (r1) | Işık kabini dikey kenar açısı (dıştan, 40 mm) | 8 | PLA | numune-basilabilir | M18 | 3.7 | 20 × 20 × 40 |
| 24 | `cab_foot.stl` (r1) | Işık kabini konum ayağı (kabin üstten geçer) | 4 | PLA | numune-basilabilir | M19 | 2.1 | 40 × 40 × 6 |
| 25 | `cab_grommet.stl` (r1) | Işık kabini hortum/kablo geçişi | 1 | PLA | olcum-bekliyor | M07, M18 | 7.7 | 58 × 7 × 26 |
| 26 | `scale_target_d4.stl` (r1) | Ölçek referansı (4 mm hücre yerine) | 1 | PLA | numune-basilabilir | M21 | 8.1 | 81.4 × 31.4 × 4 |
| 27 | `flow_cell_alt_d4.stl` (r1) | Alternatif akış hücresi, hazır M5 bağlantılı (4 mm) | 1 | PETG (PLA yalnız deneme) | olcum-bekliyor | M20 | 16.1 | 109.4 × 49.4 × 12 |
| 28 | `scale_target_d5.stl` (r1) | Ölçek referansı (5 mm hücre yerine) | 1 | PLA | numune-basilabilir | M21 | 9.1 | 81.4 × 31.4 × 4.6 |
| 29 | `flow_cell_alt_d5.stl` (r1) | Alternatif akış hücresi, hazır M5 bağlantılı (5 mm) | 1 | PETG (PLA yalnız deneme) | olcum-bekliyor | M20 | 18.7 | 109.4 × 49.4 × 12 |

**Toplam (tüm adetler, dolu üst sınır):** 632 g PLA.

## Parça ayrıntıları

### 1. `pump_cradle`: Pompa beşiği (Kamoer NKP-DC-S10)

- **Oturduğu yer:** 4 kauçuk ped üstünde, pump_seat içinde serbest (vida yok)
- **Bağlantı malzemesi:** 2 × kablo bağı 3,6 mm (motoru V'lere bağlar), 4 × kauçuk ped
- **Baskı:** Plaka tablada, destek yok; V yüzeyleri 45°
- **Fiziksel kabul:** Motor iki V'ye de oturur, kafa ön V'ye dayanır, kafa alt kenarı plakaya ≥ 3 mm boşlukla kalır, pompa çalışırken beşik devrilmez/yürümez

### 2. `pump_seat`: Pompa ped yuvası (25 mm yükselti, tepsi içi)

- **Oturduğu yer:** tepsi tabanına oturur; altında 4 kaymaz ped yuvası (aynı ped) — tepsi delinmez. İsteğe bağlı 2 × M3 delik taban levhası için
- **Bağlantı malzemesi:** 4 + 4 kauçuk ped (üstte beşik, altta kaymaz)
- **Baskı:** Taban tablada, sütunlar ve köşe direkleri yukarı, destek yok
- **Fiziksel kabul:** Beşik pedlerin üstünde hiçbir direğe değmeden durur (her yanda ~2,5 mm boşluk); elle sarsınca direğe çarpar ama çıkmaz; dolu tepside yüzmez/kaymaz
- **Montaj delikleri (kurulu koordinat, mm):** (-26.5, 0) Ø3.4 M3 (isteğe bağlı); (26.5, 0) Ø3.4 M3 (isteğe bağlı)

### 3. `valve_base`: Modüler valf tabanı (M3 ızgara, 20 mm bacak)

- **Oturduğu yer:** tepsi içinde 4 bacak üstünde (bacak altında kaymaz ped yuvası)
- **Bağlantı malzemesi:** Kullanılan ızgara deliği başına 1 × M3 somun + 1 × M3 × 8–10 vida
- **Baskı:** Ters basılır (plaka yüzü tablada, bacaklar yukarı); somun yuvaları üstte açık, destek yok
- **Fiziksel kabul:** M3 somun yuvaya elle oturur ve dönmez; adaptör vidası sıkılınca somun düşmez
- **Montaj delikleri (kurulu koordinat, mm):** (-20, -10) Ø3.4 M3, somun alttan altıgen yuvaya; (-20, 0) Ø3.4 M3, somun alttan altıgen yuvaya; (-20, 10) Ø3.4 M3, somun alttan altıgen yuvaya; (-10, -10) Ø3.4 M3, somun alttan altıgen yuvaya; (-10, 0) Ø3.4 M3, somun alttan altıgen yuvaya; (-10, 10) Ø3.4 M3, somun alttan altıgen yuvaya; (0, -10) Ø3.4 M3, somun alttan altıgen yuvaya; (0, 0) Ø3.4 M3, somun alttan altıgen yuvaya; (0, 10) Ø3.4 M3, somun alttan altıgen yuvaya; (10, -10) Ø3.4 M3, somun alttan altıgen yuvaya; (10, 0) Ø3.4 M3, somun alttan altıgen yuvaya; (10, 10) Ø3.4 M3, somun alttan altıgen yuvaya; (20, -10) Ø3.4 M3, somun alttan altıgen yuvaya; (20, 0) Ø3.4 M3, somun alttan altıgen yuvaya; (20, 10) Ø3.4 M3, somun alttan altıgen yuvaya

### 4. `valve_v_adapter`: Valf adaptörü: V-blok (yuvarlak gövde Ø10–32)

- **Oturduğu yer:** valve_base üstüne 2 × M3 (oluklu, ±5 mm kaydırılabilir)
- **Bağlantı malzemesi:** 2 × M3 × 10 + 2 × somun (tabanda), 2 × kablo bağı
- **Baskı:** Plaka tablada, destek yok
- **Fiziksel kabul:** Valf gövdesi iki V'ye oturur, kablo bağıyla sallanmaz; portlar adaptörden taşar

### 5. `valve_strap_adapter`: Valf adaptörü: düz plaka + kablo bağı (köşeli gövde)

- **Oturduğu yer:** valve_base üstüne 2 × M3
- **Bağlantı malzemesi:** 2 × M3 × 8 + 2 × somun, 2 × kablo bağı
- **Baskı:** Plaka tablada, destek yok
- **Fiziksel kabul:** Köşeli gövde raylar arasında kare durur

### 6. `tube_clip_1`: Hortum klipsi, tekli (3 × 5 mm silikon)

- **Oturduğu yer:** taban levhasına / yükseltiye 2 × M3 (veya çift taraflı bant)
- **Bağlantı malzemesi:** 2 × M3 × 8 + somun (ya da çift taraflı köpük bant)
- **Baskı:** Hortum ekseni dik basılır (halka katman katman değil, katman içinde; kırılma riski düşük, denenmedi)
- **Fiziksel kabul:** 5 mm hortum parmakla takılır, kendi ağırlığıyla düşmez, hortum ezilmez (akış darbesi değişmez)
- **Montaj delikleri (kurulu koordinat, mm):** (0, -7.9) Ø3.4 M3; (0, 7.9) Ø3.4 M3

### 7. `tube_clip_3`: Hortum klipsi, üçlü tarak

- **Oturduğu yer:** taban levhasına 2 × M3
- **Bağlantı malzemesi:** 2 × M3 × 8 + somun
- **Baskı:** tekli ile aynı
- **Fiziksel kabul:** Üç hortum yan yana, birbirine değmeden
- **Montaj delikleri (kurulu koordinat, mm):** (0, -18.2) Ø3.4 M3; (0, 18.2) Ø3.4 M3

### 8. `tube_clip_edge`: Hortum klipsi, tepsi kenarına geçmeli

- **Oturduğu yer:** tepsi duvarının üst kenarına bastırılarak takılır (delik yok)
- **Baskı:** Profil dik basılır
- **Fiziksel kabul:** Kenara sıkı oturur, hortum dışarıdan geçer, elle çekince kaymaz

### 9. `container_collar`: Numune / atık kabı yuvası (bilezik)

- **Oturduğu yer:** tepsi tabanı veya taban levhası; 3 × M3 kulak isteğe bağlı
- **Bağlantı malzemesi:** (isteğe bağlı) 3 × M3 × 8 + somun
- **Baskı:** Tablada, destek yok
- **Fiziksel kabul:** Kap bileziğe zorlamadan girer ve dik çıkar; yanlara 1 mm'den fazla oynamaz
- **Montaj delikleri (kurulu koordinat, mm):** (0, 53.15) Ø3.4 M3 (isteğe bağlı); (-46.03, -26.58) Ø3.4 M3 (isteğe bağlı); (46.03, -26.58) Ø3.4 M3 (isteğe bağlı)

### 10. `lid_tube_gland`: Kapak hortum geçişi (havalandırma delikli)

- **Oturduğu yer:** kapakta Ø10 mm delik; flanş kapağın üstünde
- **Baskı:** Flanş tablada, destek yok
- **Fiziksel kabul:** Kapağa tık diye oturur; hortum elle kaydırılır ama kendi kendine kaymaz; havalandırma deliği açık

### 11. `probe_lid_gland`: DS18B20 prob tutucu (kapak geçişi, M3 sıkma vidalı)

- **Oturduğu yer:** numune kabı kapağında Ø10 mm delik
- **Bağlantı malzemesi:** 1 × M3 × 8 + 1 × somun (sıkma vidası)
- **Baskı:** Flanş tablada, destek yok
- **Fiziksel kabul:** Prob istenen derinlikte sıkma vidasıyla durur; vida kabloyu değil çelik kılıfı sıkar

### 12. `probe_rim_clip`: DS18B20 prob tutucu (kapaksız kap kenarı klipsi)

- **Oturduğu yer:** kap ağzına geçer
- **Bağlantı malzemesi:** 1 × M3 × 10 + 1 × somun
- **Baskı:** Kanca yukarı, destek yok
- **Fiziksel kabul:** Prob suyun içinde, kap dibine değmeden durur

### 13. `esp32cam_adapter`: ESP32-CAM OV5640 adaptörü (kamera tutucu plakasına)

- **Oturduğu yer:** camera-holder taşıyıcı plakasının ÜSTÜ; 2–4 × M3, oluklar ±5 mm
- **Bağlantı malzemesi:** 2–4 × M3 × 10 + somun, 1 kablo bağı (kartı raylarda tutar)
- **Baskı:** Plaka tablada; raylardaki oluk 0,8 mm çıkıntı, destek yok
- **Fiziksel kabul:** Kart raylara kayarak girer, lehimlere/bileşenlere değmez, lens plakanın penceresinden bakar ve görüntüde hazne ortalanır
- **Montaj delikleri (kurulu koordinat, mm):** (-10, -10) Ø3.4 M3 × 10 + somun, oluk x yönünde ±5; (-10, 10) Ø3.4 M3 × 10 + somun, oluk x yönünde ±5; (10, -10) Ø3.4 M3 × 10 + somun, oluk x yönünde ±5; (10, 10) Ø3.4 M3 × 10 + somun, oluk x yönünde ±5

### 14. `tablet_leg_foot`: Tablet rafı ayağı: foot (20 mm)

- **Oturduğu yer:** üst üste geçmeli; ayak taban levhasına 2 × M3
- **Baskı:** Dik, destek yok
- **Fiziksel kabul:** Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)
- **Montaj delikleri (kurulu koordinat, mm):** (-12, -12) Ø3.4 M3; (12, 12) Ø3.4 M3

### 15. `tablet_leg_spacer_40`: Tablet rafı ayağı: spacer (40 mm)

- **Oturduğu yer:** üst üste geçmeli
- **Baskı:** Dik, destek yok
- **Fiziksel kabul:** Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### 16. `tablet_leg_spacer_20`: Tablet rafı ayağı: spacer (20 mm)

- **Oturduğu yer:** üst üste geçmeli
- **Baskı:** Dik, destek yok
- **Fiziksel kabul:** Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### 17. `tablet_leg_spacer_10`: Tablet rafı ayağı: spacer (10 mm)

- **Oturduğu yer:** üst üste geçmeli
- **Baskı:** Dik, destek yok
- **Fiziksel kabul:** Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### 18. `tablet_leg_top`: Tablet rafı ayağı: top (10 mm)

- **Oturduğu yer:** üst üste geçmeli
- **Baskı:** Dik, destek yok
- **Fiziksel kabul:** Geçmeler elle oturur, 4 ayak aynı yükseklikte (±0,3 mm)

### 19. `tablet_stop`: Tablet konum durdurucu (L)

- **Oturduğu yer:** raf levhasına M3 (oluklu)
- **Bağlantı malzemesi:** 2 × M3 × 12 + somun her biri
- **Baskı:** Tablada
- **Fiziksel kabul:** Tablet iki durdurucuya dayandığında lens raf deliğinin ortasında

### 20. `led_corner`: LED panel köşe yuvası

- **Oturduğu yer:** taban levhasına 2 × M3; iç köşesi panelin köşesine, ölçülen panele göre yerleştirilir
- **Bağlantı malzemesi:** 2 × M3 × 8 + somun her biri
- **Baskı:** Tablada
- **Fiziksel kabul:** Panel 4 köşe arasında ≤ 1 mm oynar; USB kablosu köşelere takılmaz
- **Montaj delikleri (kurulu koordinat, mm):** (18, -9) Ø3.4 M3; (-9, 18) Ø3.4 M3

### 21. `diffuser_frame`: Difüzör çerçevesi (aydınger/yağlı kâğıt)

- **Oturduğu yer:** LED panelin üstü, kamera tutucu tabanının altı; pencere optik eksende
- **Bağlantı malzemesi:** 1–2 kat aydınger kâğıdı, bant
- **Baskı:** Tablada, 0,2 mm katman
- **Fiziksel kabul:** Kâğıt düz durur; kamerada panelin LED noktaları görünmez

### 22. `cab_corner_top`: Işık kabini üst köşe açısı (3 yönlü, dıştan)

- **Oturduğu yer:** kabin üst köşelerinin dışı
- **Bağlantı malzemesi:** 3 × M3 + somun (vida boyu = levha + 2 mm + somun) ya da çift taraflı bant
- **Baskı:** Üst yüz tablada, duvarlar dik, destek yok
- **Fiziksel kabul:** Köşe 90°, kenarlardan ışık sızmaz

### 23. `cab_edge_clip`: Işık kabini dikey kenar açısı (dıştan, 40 mm)

- **Oturduğu yer:** her dikey kenara 2 adet (alt ve orta)
- **Bağlantı malzemesi:** 4 × M3 + somun ya da bant
- **Baskı:** Profil tablada
- **Fiziksel kabul:** Kenar 90°

### 24. `cab_foot`: Işık kabini konum ayağı (kabin üstten geçer)

- **Oturduğu yer:** taban levhasına / tepsiye (bant); kabin iç köşesi bunun dışına oturur
- **Baskı:** Tablada
- **Fiziksel kabul:** Kabin kaldırılıp konunca aynı yere oturur
- **Montaj delikleri (kurulu koordinat, mm):** (15, -9) Ø3.4 M3; (-9, 15) Ø3.4 M3

### 25. `cab_grommet`: Işık kabini hortum/kablo geçişi

- **Oturduğu yer:** arka levhanın alt kenarında 46 × 20 mm çentik
- **Baskı:** Dış flanş tablada
- **Fiziksel kabul:** 3 hortum + kamera kablosu sökülmeden geçer, kabin içinden bakınca ışık sızmaz

### 26. `scale_target_d4`: Ölçek referansı (4 mm hücre yerine)

- **Oturduğu yer:** kamera tutucu tabanındaki hücre durdurucularının arasına (hücre çıkarılınca)
- **Baskı:** Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar
- **Fiziksel kabul:** Delik merkezleri arası kumpasla 40,0 ± 0,1 mm ve 10,0 ± 0,1 mm; durdurucular arasında oynamadan durur

### 27. `flow_cell_alt_d4`: Alternatif akış hücresi, hazır M5 bağlantılı (4 mm)

- **Oturduğu yer:** kamera tutucu tabanında v2 hücreyle aynı yer; v2 kelepçesi ve camları aynen
- **Bağlantı malzemesi:** 2 × M5 plastik hortum bağlantısı (3 mm hortum) + her birine M5 O-ring/conta (M5 dişi tek başına sızdırmaz) ya da PTFE bant; v2 ile aynı 4 × M3 × 8
- **Baskı:** v2 gibi alt yüz tablada; dikey soketler destek istemez
- **Fiziksel kabul:** v2 hücreyle aynı sızdırmazlık ve 48 sa testleri + bağlantı 5 dk 20 cm su sütununda sızdırmaz

### 28. `scale_target_d5`: Ölçek referansı (5 mm hücre yerine)

- **Oturduğu yer:** kamera tutucu tabanındaki hücre durdurucularının arasına (hücre çıkarılınca)
- **Baskı:** Ters basılır: hedef (üst) yüz tablada, köprü yok; 0,12–0,16 mm katman, yavaş dış duvar
- **Fiziksel kabul:** Delik merkezleri arası kumpasla 40,0 ± 0,1 mm ve 10,0 ± 0,1 mm; durdurucular arasında oynamadan durur

### 29. `flow_cell_alt_d5`: Alternatif akış hücresi, hazır M5 bağlantılı (5 mm)

- **Oturduğu yer:** kamera tutucu tabanında v2 hücreyle aynı yer; v2 kelepçesi ve camları aynen
- **Bağlantı malzemesi:** 2 × M5 plastik hortum bağlantısı (3 mm hortum) + her birine M5 O-ring/conta (M5 dişi tek başına sızdırmaz) ya da PTFE bant; v2 ile aynı 4 × M3 × 8
- **Baskı:** v2 gibi alt yüz tablada; dikey soketler destek istemez
- **Fiziksel kabul:** v2 hücreyle aynı sızdırmazlık ve 48 sa testleri + bağlantı 5 dk 20 cm su sütununda sızdırmaz

## Gerekli fiziksel ölçümler

| No | Ne ölçülecek | Araç | Şu anki değer | Tür | Etkilediği parçalar |
|---|---|---|---|---|---|
| M01 | Pompa motor gövdesinin çapı (silindir kısmı) | kumpas | 28.0 | placeholder | pump_cradle |
| M02 | Pompa motor gövdesinin boyu (kafanın arka yüzünden motor arka kapağına) | kumpas | 45.0 | placeholder | pump_cradle |
| M03 | Pompa kafasının genişliği × yüksekliği × derinliği ve kafanın motor eksenine göre alt kenarı | kumpas | 42 × 42 × 30 | placeholder | pump_cradle, pump_seat |
| M04 | Pompa hortum giriş/çıkış uçlarının yeri (kafanın hangi yüzünden çıkıyor) | göz + kumpas | kafanın yanlarından | placeholder | pump_seat |
| M05 | Titreşim pedi: çap ve kalınlık (alınacak/kesilecek kauçuk ayak veya EVA) | kumpas | Ø10 × 3 | placeholder | pump_cradle, pump_seat, valve_base |
| M06 | Valf gövdesi: genişlik/çap, boy, port ekseni yüksekliği, kendi montaj delikleri var mı | kumpas | Ø10–30 aralığı | placeholder | valve_v_adapter, valve_strap_adapter |
| M07 | Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap) | kumpas | 5.0 | nominal | tube_clip_1, tube_clip_3, tube_clip_edge, lid_tube_gland, cab_grommet |
| M08 | Damlama tepsisinin kenar (duvar) kalınlığı, klipsin takılacağı yerde | kumpas | 2.0 | placeholder | tube_clip_edge |
| M09 | Numune ve atık kabı: dış çap (yuvarlak) ya da dış en × boy (köşeli), dip kısmında | kumpas / cetvel | Ø90 | placeholder | container_collar |
| M10 | Kap kapağının et kalınlığı (delinecek yerde) | kumpas | 1.5 | placeholder | lid_tube_gland, probe_lid_gland |
| M11 | Kap ağzı kenarının et kalınlığı (kapaksız kullanımda prob klipsi için) | kumpas | 2.0 | placeholder | probe_rim_clip |
| M12 | DS18B20 prob kılıfı çapı (satıcı 6 × 30 mm diyor) | kumpas | 6.0 | nominal | probe_lid_gland, probe_rim_clip |
| M13 | ESP32-CAM kartı en × boy × PCB kalınlığı (Ai-Thinker: 27 × 40,5 mm) | kumpas | 27 × 40,5 × 1,0 | standard | esp32cam_adapter |
| M14 | ESP32-CAM: PCB ön yüzünden lens ön yüzüne yükseklik ve en alçak bileşen; lens merkezinin kartın kısa kenarına ve uzun kenarına uzaklığı | kumpas | 8,5 / lens kart ortasında | placeholder | esp32cam_adapter |
| M15 | ESP32-CAM: PCB kenarından ilk lehim noktasına / bileşene mesafe (raylar kenardan ne kadar tutabilir) | kumpas / büyüteç | 0.8 | placeholder | esp32cam_adapter |
| M16 | Tablet: en × boy × kalınlık, arka kamera lensinin iki kenara uzaklığı, kamera çıkıntısı | cetvel + kumpas | - | placeholder | tablet_stop, tablet_shelf (levha) |
| M17 | Tablet kamerasının net odaklayabildiği en yakın mesafe (cetvelle deneyerek) | cetvel | 80–120 | placeholder | tablet_leg_* yüksekliği |
| M18 | Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha) | kumpas | 5.0 | placeholder | tablet_shelf_corner, cab_corner_top, cab_edge_clip, cab_grommet |
| M19 | LED kopya (tracing) paneli: dış en × boy × kalınlık, USB kablosunun çıktığı kenar | cetvel | - | placeholder | led_corner yerleşimi, ışık kabini iç ölçüsü |
| M20 | Hazır M5 hortum bağlantısı (plastik, 3 mm hortum ucu): diş boyu, altıgen anahtar ağzı, toplam boy; ya da yapıştırılacak düz bağlantının gövde çapı | kumpas | M5 × 5 mm diş | placeholder | flow_cell_alt_d4, flow_cell_alt_d5 |
| M21 | Lam (cam) kalınlığı: alt ve üst lam | kumpas | 1.1 | nominal | scale_target_d4, scale_target_d5 |

## Işık kabini kesim listesi (hazır levha, kalınlık M18)

| Levha | Adet | Ölçü (mm) |
|---|---|---|
| tavan | 1 | 310 × 220 |
| ön (kabinle birlikte kalkar) | 1 | 310 × 215 |
| arka (alt kenarında 46 × 20 çentik) | 1 | 310 × 215 |
| yanlar | 2 | 210 × 215 |
