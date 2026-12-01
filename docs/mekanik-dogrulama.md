# Mekanik doğrulama (Konu 3), 1 Aralık 2026

Bu belge, depodaki **bütün basılabilir STL dosyalarının** ve bunlardan kurulan montajların bağımsız denetimini özetler. Önceki denetim ([`mekanik-denetim.md`](mekanik-denetim.md), yalnızca akış hücresi v2 ve numuneler) yerinde duruyor; bu belge onu genişletir.

> **Önemli:** Buradaki her şey **geometri ve basit hesap**tır. Hiçbir parça yazıcıda basılmadı, gerçek cam, vida, kordon veya suyla denenmedi. "Denetimden geçti" = "dosya tutarlı ve basılabilir görünüyor"; **"üretime hazır" değildir**. Her parçanın açık fiziksel testleri 6. bölümde.

## 1. Araçlar

| Araç | Ne yapar |
|---|---|
| [`hardware/audit/mech_audit.py`](../hardware/audit/mech_audit.py) (yeni) | `hardware/` altındaki **her** STL'i (yeni eklenenler dahil, liste elle tutulmuyor) ve montajları denetler. CI'da `--strict --regen` ile çalışır; rapor GitHub Actions özetine düşer |
| [`hardware/flow-cell/audit_v2.py`](../hardware/flow-cell/audit_v2.py) (genişletildi) | Hücreye özel ölçümler + **dört adlı risk** (diken duvarı, kanal üstü plastik, 0,8 mm conta, 2 mm kelepçe) için sayısal analiz |
| [`hardware/audit/REPORT.md`](../hardware/audit/REPORT.md) | Aracın bu commit'teki tam çıktısı (İngilizce, otomatik) |

`mech_audit.py` her parça için şunları **STL dosyasından** ölçer (oluşturma betiğine güvenmez):

- **Kapalı yüzey, manifold, tutarlı yön** (trimesh + manifold3d iki ayrı kütüphane) ve **ayrık gövde sayısı** (birden fazlaysa baskıda gevşek parça çıkar: bloklayıcı).
- **Gerçek dış ölçüler**, tablada mı (z = 0), 220 × 220 × 250 mm yazıcıya sığıyor mu (Kerem'in yazıcısı kayıtlı değil; varsayım, `--bed` ile değişir).
- **İlk katman temas alanı** ve devrilme riski (yükseklik / en dar taban oranı > 5 ise brim önerisi).
- **Havada kalan katman parçaları** ve **overhang**: 0,2 mm katmanlarla dilimler; her katmanda alttaki katmanın 45° dışına taşan alanı ve bu alanın desteğe **en uzak noktası** (köprü yarı açıklığı ya da konsol boyu).
- **Duvar ve kabuk kalınlığı**: her yüzeyden içe doğru ışın atar. Yatay duvar (nozul çizgisiyle basılır): < 0,45 mm bloklayıcı, < 0,8 mm uyarı. Yatay kabuk (katmanla basılır): < 0,4 mm bloklayıcı, < 0,6 mm uyarı. Ayrıca parça içindeki **dar yarıklar** (< 0,3 mm kaynar, < 0,6 mm kapanabilir). Keskin kenarlar yanlış alarm vermesin diye 0,3 mm²'den küçük bölgeler sayılmaz.
- **Dikey delik ve altıgen yuvalar**: kesitlerden çap ve altıgen anahtar ağzı çıkarır, ISO M3 boşluk deliği (3,1–3,7), M3 kılavuz (2,45–2,95), M3 somun yuvası (AA 5,55–6,3, derinlik ≥ 2,4) ile eşleştirir.
- **Baskı yönü**: 6 eksen yönünü karşılaştırır, overhang'i yarıdan fazla azaltan bir yön varsa önerir.
- **Filament**: hacim, yüzey ve dilimleyici profili (duvar/doluluk) ile gram, metre ve TL (BOM'daki 743,79 TL/kg PETG fiyatı; PLA fiyatı BOM'da yok, aynı varsayıldı).
- **PLA / PETG ayrımı**: parçanın yeri kuralı (ıslak bölge PETG, kuru ve rijit olması gereken PLA). Kuralı olmayan yeni dosya uyarı verir.
- **Jeneratör ile depo uyumu** (`--regen`): her oluşturma betiği geçici klasöre yeniden çalıştırılır, hacim ve sınırlar depodaki STL ile karşılaştırılır. Betiği değişip STL'i güncellenmemiş dosya bloklayıcıdır.

Montajlar için:

- **Çakışma hacmi** ve **en küçük boşluk** her parça çifti için (manifold3d boolean + `min_gap`). Temas etmesi gereken çiftler (cam-cep, kelepçe-kenar) ayrıca işaretlenir.
- **Vida yığınları**: vida ekseni boyunca hangi parçanın plastiği var, somun dişi ne kadar kavranıyor, vida ucu nerede bitiyor, ucu bir parçanın dolu plastiğine giriyor mu.
- Montaj kaynakları: (a) oluşturma betiklerinden kurulanlar (hücre + kelepçe + camlar + kamera tutucu; elektronik kutusu + kapak + UNO Q kartı), (b) Konu 2'nin vereceği **GLB** sahnesi (düğüm başına bir parça) veya **JSON manifest** (`--assembly`).
- **Tolerans köşesi**: nominal 1,1 mm lamın yanında alt lam 1,0 + üst lam 1,2 mm durumu da kurulur (tutucu nominal camla basılmış varsayılır). Bu durumdaki bulgular uyarıdır (ölçüm gerektirir), bloklayıcı değil.

## 2. Mevcut parçaların sonucu

22 STL'in **hepsi** kapalı, tek gövde ve jeneratörle birebir aynı (hacim < 0,5 mm³, sınırlar < 0,01 mm). Bloklayıcı bulgu yok. 76 × 26 lam kopyaları ve eski v1 hücre de denetlendi; aşağıdaki tabloda yalnızca 75 × 25 setinin güncel parçaları var.

| Dosya | Ölçü (mm) | Gövde | En ince duvar / kabuk / yarık (mm) | Havada katman | Malzeme | Filament (g) |
|---|---|---|---|---|---|---|
| `flow_cell_v2_d4.stl` | 101 × 49 × 5,1 | 1 | 0,67 / 0,7 / 0,8 | 4 (dikenler) | PETG | 11,5 |
| `flow_cell_v2_d5.stl` | 101 × 49 × 6,1 | 1 | 0,67 / 0,7 / 0,8 | 4 (dikenler) | PETG | 14,2 |
| `clamp_d4.stl` | 64 × 49 × 3,0 | 1 | 3,3 / 3,0 / 3,4 | 0 | PETG | 8,3 |
| `clamp_d5.stl` | 64 × 49 × 2,0 | 1 | 3,3 / 2,0 / 3,4 | 0 | PETG | 5,5 |
| `coupon_barb.stl` | 20 × 8 × 6,0 | 1 | 0,7 / 0,7 / 1,0 | 2 | PLA | 0,7 |
| `coupon_ear.stl` | 10 × 10 × 5,1 | 1 | 1,65 / 2,5 / 3,4 | 0 | PLA | 0,4 |
| `coupon_frame_fit.stl` | 81 × 49 × 2,1 | 1 | 1,0 / 0,5 / 1,6 | 0 | PLA | 3,6 |
| `coupon_mesh_slot.stl` | 24 × 12 × 5,0 | 1 | 11,6 / 1,0 / 0,8 | 0 | PLA | 1,7 |
| `holder_base.stl` | 130 × 105 × 192 | 1 | 4,0 / 0,57 / 14 | 0 | PLA | 87,5 |
| `holder_carriage.stl` | 54 × 78 × 30 | 1 | 1,5 / 6,0 / 2,6 | 0 | PLA | 24,4 |
| `enclosure_base.stl` | 175 × 99 × 40,4 | 1 | 1,6 / 2,4 / **0,08** | 0 | PETG | 123,0 |
| `enclosure_lid.stl` | 180 × 104 × 12,4 | 1 | 1,6 / 0,6 / 2,0 | 0 | PETG | 66,6 |

**Filament, her güncel parçadan bir adet:** PETG ≈ 229 g (≈ 170 TL), PLA ≈ 118 g (≈ 88 TL). Numuneler PLA, hücre PETG hedefli (şimdilik numune ve ilk hücre PLA ile basılacak, bkz. `mekanik-denetim.md` §5). Toplam bir kilogramlık makaranın üçte biri kadar; filament satın alımı gerekmez.

**Delik ve somun eşleşmeleri:** hücre kulakları 4 × Ø3,4 (M3 boşluk) + 4 × altıgen AA 5,9 (M3 somunu 5,5 + 0,4; 2,5 mm derin ≥ 2,4 somun), kelepçe 4 × Ø3,4, kutu tabanı 8 × Ø2,6 (M3 kılavuz / kendinden kılavuzlu), kapak 4 × Ø3,4 + Ø16,2 buton (BOM #9 16 mm buton) + Ø5 güç düğmesi erişimi, kızak 10 × Ø3,4 ızgara. `coupon_frame_fit` somun yuvasının 1,0 mm sığ olması bilinçli (1 Ara düzeltmesi; numune yalnızca delik hizasını sınar).

## 3. Bulunan kusurlar (sahiplerine iletildi)

| # | Dosya | Bulgu | Önerilen düzeltme | Önem |
|---|---|---|---|---|
| 1 | `camera_holder.py` | 4 mm hücrede tutucunun 4 durdurucusunun üstü (z = 10,1) kelepçenin alt yüzünden (z = 10,2) yalnızca **0,10 mm** aşağıda. Alt lam 1,0 mm gelirse kelepçe durduruculara **oturur**: hücre kelepçeden asılı kalır, alt cam tabana basmaz, hücre yerine tam oturmaz. 5 mm hücrede boşluk 1,1 mm (sorun yok) | `Params.stop_h` 5,0 → 4,0 (4 mm hücrede de 1,1 mm boşluk) ve STL'leri yeniden üret | Orta: baskıdan önce düzeltilmeli |
| 2 | `enclosure.py` | Taban STL'i z = −2,4'ten başlıyor (taban plakası tablanın altında dışa aktarılmış) | Dışa aktarmada `translate([0, 0, floor])` | Düşük: dilimleyici zaten tablaya indirir |
| 3 | `enclosure.py` | MOSFET yuvası 2'nin sağ-arka ray köşesi ile arka-sağ kapak sütunu arasında (x 164,7, y 88) **0,08 mm** yarık: baskıda kaynar, modelde hata işareti | Rayı sütuna birleştir ya da ≥ 0,6 mm aç | Düşük |
| 4 | `camera_holder.py` | Arka destek kaburgası taban plakasının arka kenarından 1 mm taşıyor (y 62 → 63) ve ucu z = 4 mm'de havada | `base_y1` 62 → 63 ya da kaburga 14 → 13 mm | Çok düşük (kozmetik) |

Mevcut akış hücresi v2 dosyaları **değiştirilmedi** ve değiştirilmesi önerilmiyor; risklerin hepsi numune testleriyle ölçülecek (4. bölüm).

## 4. Adı geçen dört risk

### 4.1 Hortum dikeni duvarı 0,7 mm

Ölçülen: 0,70 mm (3,0 mm gövde, 1,6 mm delik), 0,4 mm nozulla tam iki çizgi. Dikenler yatay basılıyor; ilk katmanları tablaya değmiyor (hücrede z = 0,3 mm'den itibaren 4 havada parça, `coupon_barb`'da z = 1,3 mm'de 2 parça), en uzak desteksiz nokta 5,3 mm.

Kırılma tahmini (kesit modülü 2,44 mm³): katman yönünde ~40 MPa varsayımıyla diken ucuna **~10 N** yanal kuvvet kırar. Yatay diken katman boyunca eğilir (güçlü yön); dikey basılan bir diken (yeni bir parçada) katmanlar arası ~15 MPa ile **~4 N**'da kırılır, yani 2,5 kat zayıf. Bu yüzden Konu 1'in olası "hazır bağlantılı alternatif hücre"sinde dikey diken yerine hazır PP/PE bağlantı tercih edilmeli.

**Kabul:** `coupon_barb` delik açık, 3 mm hortum geçip tutuyor, hortum takılıyken 10 bükme sonrası çatlak yok.

### 4.2 Kanal üstü plastik (0,6 mm kural, ölçülen 0,66 mm)

Çıkış deliği ile conta oluğu arasında 0,66 mm = 3 katman. %100 dolulukta dilimleyici bunu 3 katı katman yapar, seyrek dolgu olamaz. Sızıntı yolu: delik → oluk → contanın dış tarafı. Su basıncıyla 3 katmanlık kabuğun buluştuğu tek yer burası. **Kabul:** kuru delik testinde (rehber 04, adım 3) oluk dibi kuru. Başarısızsa modeli değiştirmeden önce 0,15 mm katmanla (4 katman) yeniden basın.

### 4.3 0,8 mm silikon kordon: tolerans yığını

Kordonun yeri = oluk derinliği + (cep derinliği − lam kalınlığı) (kelepçe kenara oturuyorsa). Nominal (oluk 0,5, cep 1,1, kordon 0,8): lam 1,0 / 1,1 / 1,2 mm → %25 / %38 / %38 sıkışma.

Yarım katmanlık baskı hatası (oluk 0,4–0,6, cep 1,0–1,2) + lam 1,0–1,2 + kordon 0,75–0,85 → 81 kombinasyonda **%0–53** sıkışma; **6 kombinasyon < %10 (muhtemel sızıntı)**, 26'sı > %40. En kötüsü: oluk 0,6 + cep 1,2 + lam 1,0 → kordon hiç sıkışmıyor.

Sonuç: sızdırmazlığı tasarım değil **ölçüm** belirler. `coupon_frame_fit` basıldıktan sonra lamla birlikte cep ve oluk derinliğini kumpas/kâğıtla ölçün; 0,8 veya 1,0 mm kordon ya da lam kenarının altına bir iki kat 0,1 mm bant şim seçerek sıkışmayı %15–30'a getirin. Model değişikliği gerekmez.

### 4.4 2 mm kelepçe (5 mm hücre)

Kordon camı yukarı iter; cam ve kelepçenin iki uzun şeridi, vida hatları arasında (48 mm) birlikte eğilir. Kordon kuvveti **ölçülmedi**; 0,1 / 0,3 / 0,5 N/mm varsayımıyla orta noktadaki kalkma (ankastre … basit mesnet):

| Kelepçe | Malzeme | 0,1 N/mm | 0,3 N/mm | 0,5 N/mm |
|---|---|---|---|---|
| 2 mm | PLA | 0,01–0,06 | 0,04–0,19 | 0,06–0,32 |
| 2 mm | PETG | 0,01–0,07 | 0,04–0,22 | 0,07–0,37 |
| 3 mm | PLA | 0,01–0,04 | 0,02–0,11 | 0,04–0,18 |
| 3 mm | PETG | 0,01–0,05 | 0,03–0,15 | 0,05–0,25 |

Nominal kordon ezilmesi 0,2–0,3 mm; 2 mm PETG kelepçede 0,22 mm'lik kalkma bunun büyük kısmını uzun kenarların ortasında yer. 3 mm kelepçe kalkmayı ~%40 azaltır. PLA'nın E modülü yüksek ama sabit yük altında sünüyor (48 saat sonunda vidaları kontrol). **Öneri:** önce 4 mm hücre + 3 mm kelepçe; 5 mm hücre gerekirse 3 mm kelepçe + M3 × 10 (README'deki yedek plan). **Kabul:** sıkılmış kelepçede uzun kenar ortasında 0,05 mm sentil / ince kâğıt cam ile kelepçe arasına girmemeli; 10 dk akış + kâğıt havlu testinde uzun kenarlarda ıslaklık yok.

Ek tolerans bulgusu: 1,2 mm lam cepten 0,1 mm taşar; kelepçe plastiğe değil **cama** basar (montaj denetiminde 64 mm³ temas). Vidaları hafif sıkın veya 1,0–1,1 mm lam kullanın.

## 5. Montaj ve kamera geometrisi

**Hücre + kelepçe + camlar + kamera tutucusu** (4 ve 5 mm, kızak en alt ve en üst konumda): çakışma yok. Kelepçe vidaları M3 × 8: 4 mm hücrede 3 mm kelepçe + 2,5 mm kulak plastiği, 5 mm hücrede 2 + 3,5 mm; **somun dişinin tamamı (2,4 mm) kavranıyor**, vida ucu hücre tabanının 0,1 mm üstünde bitiyor (tolerans köşesinde de tabanın üstünde). Tek bulgu yukarıdaki #1 (durdurucu–kelepçe 0,1 mm).

**Elektronik kutusu + kapak + UNO Q kartı:** çakışma yok. Kapak vidası M3 × 10: 2,4 mm kapak + 7,6 mm sütunda Ø2,6 kılavuz deliğinde. UNO Q vidası M3 × 6: 1,6 mm kart + 4,4 mm ayakta. UNO Q yalnızca kart kalınlığında modellendi (üstündeki bileşenler yok); kart üstü yükseklik kontrolü Konu 2'nin kutusunda tekrarlanacak.

**Kamera görüş alanı:** tutucunun cetveli 22–155 mm (hazne orta düzleminden kamera plakasının **alt** yüzüne). Plakanın üstüne oturan lens 6 mm (+ adaptör) daha uzakta, yani lens ≥ 28 mm. 48 mm görüş genişliği için gerekli lens mesafesi: 40° → 66, 50° → 51, 60° → 42, 66° → 37, 70° → 34, 80° → 29 mm; **hepsi aralıkta**. 100° ve üstü lenslerde (geniş açılı OV5640 modülleri) tutucu yeterince yaklaşamaz, görüntü daha geniş alanı kapsar (1280 px'de 13–19 px/mm). Plakadaki Ø22 mm pencere 6 mm kalınlıkta: plakaya oturan bir lens için **123°** tam açıdan geniş lensler pencere kenarında kırpılır. Planlanan OV5640 modülünün lens açısı ve yakın odak mesafesi **bilinmiyor** (#51): odak testi yapılmadan adaptör ve yükseklik kesinleşmez. Tablet kamerası 80–120 mm'den yakına odaklanamıyorsa 100–150 mm alan görür (1280 px'de 7–10 px/mm, yetişkin *D. magna* ~25 px).

## 6. Fiziksel olarak hâlâ doğrulanması gerekenler

| Parça | Açık test | Hangi araç / rehber |
|---|---|---|
| Lam | Uzunluk, genişlik, kalınlık (kumpas) → 75 × 25 mi 76 × 26 mı | `mekanik-denetim.md` §2.1 |
| `coupon_frame_fit` | Lam girer mi, oluk açık mı, **cep ve oluk derinliği** (4.3 için), kelepçe delikleri hizalı mı | §4.3 |
| `coupon_ear` | M3 somun yuvaya girer, vida diş alır | — |
| `coupon_mesh_slot` | 0,8 mm yarık açık, ağ şeridi girer | — |
| `coupon_barb` | Delik açık, hortum tutuyor, 10 bükme | §4.1 |
| Hücre (PLA → PETG) | Kuru delik testi (oluk dibi kuru), sızdırmazlık 10 dk, 48 saat statik, 48 saat *Daphnia* bekletme | §4.2, rehber 04 |
| Kelepçe | 0,05 mm sentil testi, 48 saat sonra vida sıkılığı (sünme) | §4.4 |
| Kamera tutucu | #1 düzeltmesinden **sonra** basılmalı; hücre durdurucular arasına zorlanmadan girip çıkar; kızak sallanmaz | `camera-holder/README.md` |
| Kamera | Lens açısı + en yakın net mesafe → tutucu yüksekliği, mm/px kalibrasyonu (#53) | §5 |
| Elektronik kutusu | UNO Q'nun USB-C ve LED matris konumu kâğıt çıktı üzerinde; MOSFET modül ölçüsü | `enclosure/README.md` |

## 7. Yeni parçalar (Konu 1) ve bütünleşik cihaz (Konu 2) nasıl denetlenecek

`hardware/` altına eklenen her STL otomatik olarak denetime girer. Malzeme kuralı yoksa uyarı verir; yeni klasörler için `RULES` listesine bir satır eklenmeli. Jeneratörü olan klasörler `GENERATORS` listesine eklenince `--regen` onları da karşılaştırır. Montaj için Konu 2'den beklenen biçim:

```json
{"name": "AquaSentinel cihazı",
 "parts": [{"name": "tepsi", "stl": "stl/tray.stl", "translate": [0, 0, 0], "rotate_deg": [0, 0, 0]}],
 "allowed_contact": [["tepsi", "pompa_braketi"]],
 "fasteners": [{"name": "pompa vidası", "d": 3, "length": 10, "head": [x, y, z], "dir": [0, 0, -1], "nut": false}],
 "min_gap": 0.2}
```

ya da her parçası ayrı düğüm olan bir GLB sahnesi: `python hardware/audit/mech_audit.py --assembly <dosya>`.

### 7.1 Konu 2 ara denetimi (dal `claude/project-thread-v29n1o`, commit 3891544; PR #75 olarak merge edildi)

Kutu v2 (taban, kapak, marka plakası, ayak) ve tepsi köşesi: hepsi kapalı, tek gövde, taban artık z = 0'da (3. bölümdeki #2 ve #3 v1 kutusuna aitti, v2'de geçersiz). Bulgular (sahibine iletildi):

| Parça | Bulgu | Öneri |
|---|---|---|
| `enclosure_brand_plate.stl` | Alt satır yazısı ("Daphnia biyolojik erken uyarı", 3,2 mm normal) çizgileri **0,25 mm**: 0,4 mm nozul basamaz, harfler kaybolur | ≥ 4,5 mm kalın yazı ya da çizgi ≥ 0,5 mm |
| `enclosure_lid.stl` | Oyma RESET/POWER yazılarında harfler arası/iç boşluklar **0,25 mm** duvar bırakıyor | 5 mm yazı ya da harf aralığını aç |
| `enclosure_base.stl` | Ön duvarda z = 31,5'te 30 mm köprü (x 150–180, muhtemelen şalter/jak açıklığı) | PETG'de sarkabilir: üst kenara 45° pah/kemer ya da yalnız oraya destek |
| `enclosure_base.stl` | Sol duvar iç yüzünde (0,1; 105,7; 18,4) 0,09 mm yarık | Birleştir ya da ≥ 0,6 mm aç |
| GLB montajı | **Katı parçalar arasında çakışma yok.** Kablo modeli atık kabının içinden 120 mm boyunca (x 272–392, z 55–76), pompa gövdesinin içinden ve tepsi duvarının içinden (x ≈ 403) geçiyor; hortum kabinin duvarı boyunca (x 192–276, y 120–279, z 50–74) ve tutucu tabanının arkasından (x 138–153, y 257) geçiyor | Gerçek güzergâh: kablo tepsi kenarının üstünden, kabın etrafından; kabin için hortum yarığı |
| GLB montajı | Kelepçe – tutucu tabanı 0,10 mm (3. bölüm #1, Konu 1'de düzeltilecek) | `stop_h` 4,0 |

Hortumun numune/atık kabına, pompa ve valf ağızlarına girmesi ve sıcaklık probunun suda olması beklenen temaslardır.

### 7.2 Konu 1 ara denetimi (PR #74, dal `claude/project-thread-st1uob`)

29 yeni STL'in hepsi kapalı, tek gövde ve `parts.py` ile aynı. Kamera tutucu düzeltmesi (`stop_h` 4,0) doğrulandı: 4 mm hücrede kelepçe ile durdurucu arası 1,1 mm. Bir takım Konu 1 parçası: PETG ≈ 176 g, PLA ≈ 106 g.

| Parça | Bulgu | Önem |
|---|---|---|
| `lid_tube_gland`, `probe_lid_gland` | Hortum/prob deliği ve havalandırma **kör**: kesim sap boyundan 0,4 mm kısa, uçta 0,4 mm kapak kalıyor | Bloklayıcı |
| `probe_rim_clip` | Somun yuvası ile prob kovanı arası 0,31 mm; z = 5,1'de havada başlayan parça; 0,06 mm yarık | Bloklayıcı |
| `tablet_leg_top` | 40 × 40 mm tavan desteksiz (z = 10,1) | Baskı yönü/destek |
| `scale_target_d4/d5` | 13 mm köprü; 180° çevrilince overhang yok | Baskı yönü |
| Hortum klipsleri | %72 açıklık makul (sert tüpte ~%2,7 uzama); dudak uçları 24° bıçak ağzı | Uçları körelt |
| `esp32cam_adapter` | Ray dudakları 0,7 mm | ≥ 1,2 mm önerilir; kart ölçülmeli |
| `flow_cell_alt_d4/d5` | Ø4,2 (M5 kılavuz) 6 mm derin, altında 1,1 mm taban; basılabilir | Diş sızdırmazlığı fiziksel test |
| `cab_foot`, `led_corner` | 0,02 mm yarık | Düşük |

### 7.3 Son durum (main, #74 ve #75 merge edildikten sonra)

7.1 ve 7.2'deki bulguların hepsi düzeltildi ve yeniden denetlendi. Konu 1 @89c9992 ve Konu 2 @0c26b1b: bloklayıcı yok. Kabin ile LED köşeleri arasındaki çakışma (890 mm³) de giderildi. Main'de `mech_audit.py --strict --regen --assembly hardware/assembly/aquasentinel_assembly.glb` 0 bloklayıcıyla geçiyor: 60 STL ve montaj, bütün STL'ler jeneratörleriyle aynı. Montajda katı parçalar arasında çakışma yok. Kalan uyarılar ölçüm bekliyor, tasarım hatası değil:

- Bez ile kap kapağı arası 0,06 mm (kapak kalınlığı ölçülünce kontrol edilecek).
- Kelepçe ile cam arası 0,1 mm (kordon payı).
- Kutu tabanında 22 mm köprü.

CI her PR'da bu denetimi çalıştırıyor, yani yeni bir parça ya da montaj değişikliği aynı kontrollerden geçmeden main'e giremiyor.
