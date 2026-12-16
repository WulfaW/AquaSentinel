# Ölçüm formu (Kerem / WulfaW)

Tek form. Değerleri mm olarak, kumpasla, bir ondalık basamakla yazın; mümkünse parçanın fotoğrafını kumpasla birlikte çekin. Aynı tablo CSV olarak `OLCUM_FORMU.csv` içinde (Excel/Sheets).

## A. Ölçümler

| No | Ölçülecek | Araç | Şimdi varsayılan | Bekleyen parçalar | Ölçülen değer |
|---|---|---|---|---|---|
| Lam | Lamın uzunluğu × genişliği × kalınlığı (mm) | kumpas | 75 × 25 × 1,0–1,2 (varsayım) | P01–P10 (dosya seti seçimi) |  |
| T1 | Tepsi: iç en × boy × yükseklik ve dış en × boy | kumpas / şerit metre | iç 470 × 350 × 45 (yer tutucu) | P15, tüm cihaz yerleşimi |  |
| T2 | Taban levhası kalınlığı (vida boyları 5 mm'ye göre seçildi: M3 × 25 kutu, M3 × 12 köşe tutucu) | kumpas | 5 | P11, P14, P15 |  |
| K1 | Basılmış P05 hücrenin çerçeve dış ölçüsü, kulaklar hariç (±0,3 mm içinde mi) | kumpas | 81,4 × 31,4 (76×26: 82,4 × 32,4) | P09, P10 |  |
| E-a | MOSFET modülü (LR7843) dış ölçüsü | kumpas | ≤ 42 × 21 | P11 |  |
| E-b | KCD4 şalter: panel kesiti ve gövde derinliği | kumpas | 30 × 22 kesit, 28 derin | P11 |  |
| E-c | 12 V jak gövdesi: Ø ve terminalli boy | kumpas | Ø11, 34 | P11 |  |
| E-d | Reset butonu: somunla panel altı derinliği | kumpas | 25 | P11 |  |
| E-e | Kablo dış çapları (pompa, valf, DS18B20) | kumpas | ≤ 6 | P11, P12 |  |
| E-f | UNO Q 1:1 kâğıt çıktısı: USB-C ve LED matris konumu hizalı mı (evet/hayır) | kâğıt çıktı | Arduino çiziminden | P11, P12 |  |
| M01 | Pompa motor gövdesinin çapı (silindir kısmı) | kumpas | 28.0 (placeholder) | P17 |  |
| M02 | Pompa motor gövdesinin boyu (kafanın arka yüzünden motor arka kapağına) | kumpas | 45.0 (placeholder) | P17 |  |
| M03 | Pompa kafasının genişliği × yüksekliği × derinliği ve kafanın motor eksenine göre alt kenarı | kumpas | 42 × 42 × 30 (placeholder) | P16, P17 |  |
| M04 | Pompa hortum giriş/çıkış uçlarının yeri (kafanın hangi yüzünden çıkıyor) | göz + kumpas | kafanın yanlarından (placeholder) | P16 |  |
| M05 | Titreşim pedi: çap ve kalınlık (alınacak/kesilecek kauçuk ayak veya EVA) | kumpas | Ø10 × 3 (placeholder) | P16, P17, P18 |  |
| M06 | Valf gövdesi: genişlik/çap, boy, port ekseni yüksekliği, kendi montaj delikleri var mı | kumpas | Ø10–30 aralığı (placeholder) | P19, P20 |  |
| M07 | Silikon hortum dış çapı (3 × 5 mm hortum, gerçek dış çap) | kumpas | 5.0 (nominal) | P21, P22, P23, P25, P40 |  |
| M08 | Damlama tepsisinin kenar (duvar) kalınlığı, klipsin takılacağı yerde | kumpas | 2.0 (placeholder) | P23 |  |
| M09 | Numune ve atık kabı: dış çap (yuvarlak) ya da dış en × boy (köşeli), dip kısmında | kumpas / cetvel | Ø90 (placeholder) | P24 |  |
| M10 | Kap kapağının et kalınlığı (delinecek yerde) | kumpas | 1.5 (placeholder) | P25, P26 |  |
| M11 | Kap ağzı kenarının et kalınlığı (kapaksız kullanımda prob klipsi için) | kumpas | 2.0 (placeholder) | P27 |  |
| M12 | DS18B20 prob kılıfı çapı (satıcı 6 × 30 mm diyor) | kumpas | 6.0 (nominal) | P26, P27 |  |
| M13 | ESP32-CAM kartı en × boy × PCB kalınlığı (Ai-Thinker: 27 × 40,5 mm) | kumpas | 27 × 40,5 × 1,0 (standard) | P28 |  |
| M14 | ESP32-CAM: PCB ön yüzünden lens ön yüzüne yükseklik ve en alçak bileşen; lens merkezinin kartın kısa kenarına ve uzun kenarına uzaklığı | kumpas | 8,5 / lens kart ortasında (placeholder) | P28 |  |
| M15 | ESP32-CAM: PCB kenarından ilk lehim noktasına / bileşene mesafe (raylar kenardan ne kadar tutabilir) | kumpas / büyüteç | 0.8 (placeholder) | P28 |  |
| M16 | Tablet: en × boy × kalınlık, arka kamera lensinin iki kenara uzaklığı, kamera çıkıntısı | cetvel + kumpas | - (placeholder) | P34, tablet_shelf (levha) |  |
| M17 | Tablet kamerasının net odaklayabildiği en yakın mesafe (cetvelle deneyerek) | cetvel | 80–120 (placeholder) | tablet_leg_* yüksekliği |  |
| M18 | Raf / kabin levhasının kalınlığı (PVC köpük, mukavva veya köpük levha) | kumpas | 5.0 (placeholder) | P33, P37, P38, P40, tablet_shelf_corner |  |
| M19 | LED kopya (tracing) paneli: dış en × boy × kalınlık, USB kablosunun çıktığı kenar | cetvel | - (placeholder) | P35, P39, led_corner yerleşimi, ışık kabini iç ölçüsü |  |
| M20 | Hazır M5 hortum bağlantısı (plastik, 3 mm hortum ucu): diş boyu, altıgen anahtar ağzı, toplam boy; ya da yapıştırılacak düz bağlantının gövde çapı | kumpas | M5 × 5 mm diş (placeholder) | P42, P43 |  |
| M21 | Lam (cam) kalınlığı: alt ve üst lam | kumpas | 1.1 (nominal) | P41, P44 |  |

Elektronik ölçümler (E1–E10: adaptör, güç, MOSFET modülleri) ayrı rehberdedir: depoda `docs/ekip/09-elektronik-montaj.md`; sonuçları Issue #11'e yazın.

## B. Numune sonuçları (P01–P04)

**P01 Çerçeve uyum numunesi** (basıldı mı? tarih / sonuç: ______)

- [ ] Çerçeve (kulaklar hariç) 81,4 × 31,4 mm ±0,3 (76×26: 82,4 × 32,4)
- [ ] Lam elle zorlamadan girer, kenarlarda ≤ 0,5 mm boşluk
- [ ] Conta oluğu baştan sona açık, tabanı düz
- [ ] 4 adet Ø3,4 delikten M3 vida geçer; delik aralıkları kumpasla dosyadakiyle aynı (P06 ile hizalama P06 basılınca doğrulanır)
- [ ] Cep derinliği ve lam kalınlığı kumpasla yazıldı: conta seçimi buna göre (Konu 3 tahmini: tolerans yığınının 81 kombinasyonundan 6'sında ezilme < %10, yani sızıntı riski; bkz. numune-duzeltme.md)

**P02 Kulak (somun) numunesi** (basıldı mı? tarih / sonuç: ______)

- [ ] Somun yuvaya parmakla veya hafif bastırarak girer, döndürünce dönmez
- [ ] M3 × 8 vida elle sonuna kadar dişler

**P03 Elek yarığı numunesi** (basıldı mı? tarih / sonuç: ______)

- [ ] Yarık 4 mm derinlik boyunca açık (ışığa tutunca görünür)
- [ ] Elek şeridi yarığa kürdanla girer
- [ ] Taban tek parça, iki yarım ayrılmıyor

**P04 Hortum dikeni numunesi** (basıldı mı? tarih / sonuç: ______)

- [ ] Ø1,6 delik baştan sona açık (0,8 mm tel geçer)
- [ ] 3×5 hortum ≥ 5 mm itilerek takılır, hafif çekmede çıkmaz
- [ ] Hortum takılıyken 10 kez hafif bükme: çatlak yok

## C. Her numune için gönderin

- Fotoğraf (üstten ve yandan, yanında kumpas) 
- Kullanılan filament markası/rengi, nozul, katman, sıcaklık
- Sonuç → Issue #55
