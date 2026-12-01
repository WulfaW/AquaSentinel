# Mekanik denetim: akış hücresi v2 ve kamera tutucu (1 Aralık 2026)

Kapsam: `hardware/flow-cell/` (v2 hücre, kelepçe, 4 numune) ve kamera tutucusu (#55, #57, #10). Yöntem: depodaki STL dosyaları **oluşturma betiğinden bağımsız** olarak ölçüldü ([`hardware/flow-cell/audit_v2.py`](../hardware/flow-cell/audit_v2.py): dosyaları 0,2 mm katmanlara dilimler, havada kalan parçaları, plastik kalınlıklarını, cam ve conta toleranslarını hesaplar). Bu belgedeki **hiçbir şey yazıcıda, gerçek camla veya suyla denenmedi**; tüm sayılar tasarım değeridir. Hiçbir parça "üretime hazır" değildir.

Numuneler **PLA** ile basılacak (PETG elde yok). PLA farkları aşağıda ayrıca var.

## 1. Sonuç özeti

| Konu | Durum | Ne yapıldı |
|---|---|---|
| 8 STL kapalı, tek parça, betikle aynı | ✅ doğrulandı (yeniden üretilen dosyalar hacim ve sınırlarda birebir aynı) | — |
| `coupon_frame_fit` kulakları | ❌ **hata bulundu, düzeltildi** | Numune 2,1 mm kalın ama somun yuvası 2,6 mm derin: altıgen yuva kulağı baştan sona deliyordu, 3,4 mm vida deliği yoktu. Numune kelepçe deliklerinin hizasını gösteremezdi. Yuva numunede 1,1 mm'ye indirildi, üstte 1 mm plastik ve 3,4 mm delik kaldı. Gerçek hücre etkilenmedi |
| Cam lam ölçüsü | ⚠️ **risk, alternatif hazır** | Cep 75,4 × 25,4 mm. Türkiye'de satılan lamların çoğu **26 × 76 mm**; bunlar cebe **girmez**. `--slide 76x26` seçeneği eklendi, hazır dosyalar `stl/v2/slide_76x26/` |
| Hortum dikenleri | ⚠️ bilinen risk, ölçüldü | Dikenlerin ilk katmanları tablaya değmiyor: z = 0,3 mm'den itibaren **havada başlayan 4 parça** (x = ±42…45 mm). `coupon_barb`'da z = 1,3 mm'de. Duvar 0,7 mm |
| Çıkış deliği üstü plastik | ⚠️ ince ama kurala uygun | Oluk altında 0,66 mm (d4 ve d5), cep tabanı altında 1,16 mm. Tasarım kuralı 0,6 mm |
| Conta ezilmesi | ✅ 0,8 mm kordonla uygun | 1,0 mm lam: %25, 1,1 mm: %38 (yüksek tarafta), 1,2 mm: %38 ve kelepçe camın üstüne biner |
| Somun yuvası, vida boyu | ✅ | 5,9 mm yuva / 5,5 mm somun: dönmez. M3 × 8 ucu hücre tabanının 0,1 mm üstünde; hücre zaten alt camının üstünde durduğu için sallanmaz |
| Mesh yarığı | ✅ geometri doğru, baskı belirsiz | 0,8 mm yarık 0,4 mm memeyle sınırda; `coupon_mesh_slot` bunu ölçer |
| Kamera tutucusu | 🆕 depoda yoktu, tasarlandı | Parametrik taban + kolon + kayar kızak, 22–155 mm, çakışma kontrolleri ([README](../hardware/camera-holder/README.md)) |

## 2. Bulguların ayrıntısı

### 2.1 Cam lam ölçüsü (baskıdan önce mutlaka)

Cep, 75 × 25 mm lam ve 0,4 mm toplam boşlukla 75,4 × 25,4 mm. ISO 8037-1 ve piyasa: 75 × 25, **76 × 26** ve 76,2 × 25,4 mm (3 × 1 inç) lamlar yaygın; ayrıca ±0,5 mm üretim farkı olabilir. 76 × 26 lam 0,6 mm büyük kalır, cebe hiç girmez.

**Yapılacak:** elinizdeki lamı kumpasla ölçün (uzunluk, genişlik, kalınlık). 75 × 25 ise `stl/v2/`, 76 × 26 ise `stl/v2/slide_76x26/` dosyalarını basın. Başka bir ölçüyse: `python hardware/flow-cell/flow_cell.py --slide <uzunluk>x<genişlik>` (bana söylerseniz ben üretirim). Kamera tutucusunun tabanı da hücreye göre değişir (`camera_holder.py --slide 76x26`).

Kalınlık: cep 1,1 mm derin. 1,0 mm lam 0,1 mm içeride kalır (kelepçe kenara oturur, en iyisi). 1,2 mm lam 0,1 mm taşar ve kelepçe camın üstüne biner: vidaları çok hafif sıkın.

### 2.2 Conta ezilmesi (oluk 1,6 × 0,5 mm, kelepçe kenara dayanınca)

| Lam kalınlığı | 0,8 mm kordon | 1,0 mm kordon | Kelepçe |
|---|---|---|---|
| 1,0 mm | %25 | %40 | kenarda |
| 1,1 mm | %38 | %50 | kenarda |
| 1,2 mm | %38 | %50 | camın üstünde (0,1 mm) |

Statik yüzey contalarında olağan aralık %15–30. 0,8 mm kordon 1,0 mm lamla ideal, 1,1–1,2 mm lamla biraz sıkı ama silikon yumuşak olduğu için kabul edilebilir. 1 mm kordon kullanmayın. Kürlenmiş silikon şerit kullanılırsa yüksekliği kontrolsüz: kürlendikten sonra şeridin cep tabanından ~0,3 mm yüksekte olduğunu ölçün (lamı koyup kenardan bakarak veya kâğıt şeritle).

### 2.3 Hortum dikenleri (en olası başarısızlık)

Diken ekseni girişte z = 2,0 mm; çıkıntılar tablanın 0,2 mm, gövde 0,5 mm üstünde başlıyor. Dilimleyici bu ilk katmanları **havada** basar (denetim 4 ayrı yüzen parça buldu). Ayrıca gövde duvarı 0,7 mm (0,4 mm memeyle iki çizgi) ve PLA, PETG'den kırılgandır: hortum takarken diken kırılabilir.

### 2.4 Çıkış deliğinin üstü

Oluğun geçtiği yerde delik üstünde 0,66 mm (3 katman) plastik var. Burası sızarsa su oluğa, oradan contanın dış tarafına ve hücre dışına geçebilir. %100 doluluk ve iyi ayarlı PLA genelde su geçirmez; ama ilk ıslak testte **özellikle bu bölgeye** bakılmalı (bkz. 4. bölüm, adım 3).

### 2.5 Kelepçe

PLA'nın esneklik modülü (~3,5 GPa) PETG'den (~2 GPa) yüksek, yani 2 mm kelepçe PLA'da PETG'den daha sert; README'deki "2 mm kelepçe esneyebilir" endişesi PLA'da azalır. Buna karşılık PLA sabit yük altında zamanla sünebilir (creep): 48 saatlik testin sonunda vidaların hâlâ sıkı olduğunu ve contanın sızdırmadığını kontrol edin.

## 3. Numuneler başarısız olursa: hazır alternatifler

Önce en ucuz, satın alma gerektirmeyen çözüm; satın alma yalnızca son çare ve onayla.

| Numune sonucu | 1. çözüm (bedava) | 2. çözüm | Son çare |
|---|---|---|---|
| **Lam cebe girmiyor** | Lamı ölçün; 76 × 26 ise `slide_76x26` dosyaları. Sıkıysa `slide_clearance` 0,4 → 0,6 (bana ölçüyü yazın) | İlk katman taşması (fil ayağı) ise dilimleyicide "elephant foot compensation" 0,2 mm | — |
| **Cam cepte boşluklu, oynuyor** | Sorun değil: cam kelepçeyle tutulur, conta sızdırmazlığı sağlar | Boşluk > 0,5 mm ise `slide_clearance` 0,2 | — |
| **Oluk kapanmış / bozuk** | Oluğu maket bıçağı veya 1,5 mm matkap ucuyla elle temizleyin | Dilimleyicide "ironing" kapalı, ilk katman çizgi genişliği 0,4 | Oluk yerine kordonsuz: cam kenarına ince, kürlenmiş silikon şeridi (README'deki yöntem) |
| **Somun yuvaya girmiyor** | Somunu havyayla ısıtıp yerine bastırın (PLA'da kolay) | `nut_af` 5,9 → 6,1 | — |
| **Vida dişlemiyor / somun dönüyor** | Somunu bir damla silikonla sabitleyin | — | — |
| **Mesh yarığı kapalı veya çok dar** | Yarığa 0,8 mm iğne / maket bıçağı ucuyla açın | Ağ şeridini yarığa değil, yarığın iki yanına kürdanla silikonla yapıştırın | `mesh_slot_w` 1,0 mm (ağ + silikon için yeterli) |
| **Mesh yarığı çok geniş, ağ oynuyor** | Ağı yarığa koyup iki ucundan silikonla sabitleyin (rehber 04, adım 3 zaten bunu söylüyor) | — | — |
| **Diken sarkık, delik kapalı** | Dilimleyicide **yalnızca dikenlerin altına destek** (support enforcer / "destek boyayıcı"), z boşluğu 0,2 mm. Hücrenin geri kalanı desteksiz kalır | Deliği 1,5 mm matkap ucuyla elle açın | Hazır hortum bağlantısı (PP/PE luer veya diken, **pirinç/bakır değil**) cebe silikonla yapıştırma: tasarım değişikliği ve satın alma gerektirir, önce sorun |
| **Diken hortum takarken kırılıyor** | Hortumu sıcak suda 1 dk yumuşatıp takın, dikene dik değil düz itin | Dikeni %100 dolulukla ve 5 duvarla, 0,15 mm katmanla basın | Yukarıdaki hazır bağlantı |
| **Hortum dikenden kayıyor / sızıyor** | Hortumun üstüne pamuk iplik veya ince kablo bağı | — | — |
| **Kelepçe esniyor (5 mm hücre)** | 4 mm hücreyi kullanın (3 mm kelepçe) | 3 mm kelepçe + M3 × 10 vida + kulak altına 1 mm lastik ayak (README) | — |
| **Oluk altından sızıntı (2.4)** | Hücreyi baştan basın: %100 doluluk, sıcaklığı +5 °C, akış oranı %105 | Sızan bölgeyi dışarıdan ince bir silikon katmanla kaplayın (kürlendikten sonra 48 saat bekletme testi yeniden) | — |

## 4. Fiziksel doğrulama sırası (Kerem için kontrol listesi)

Her adımın sonucu (fotoğraf + ölçü) #55'e yazılır. Bir adım geçmeden sonrakine geçilmez.

1. **Lamı ölç** (kumpas): uzunluk × genişlik × kalınlık. → Hangi dosya seti basılacak (2.1).
2. **Numuneler** (~45 dk, PLA): `coupon_frame_fit` (lam girer mi, oluk açık mı, kelepçe delikleri hizalı mı), `coupon_ear` (somun ve vida), `coupon_mesh_slot` (yarık açık mı, ağ girer mi), `coupon_barb` (delik açık mı, 3 mm hortum geçip tutuyor mu, kırılıyor mu). Dikeni hortum takılıyken 10 kez hafifçe bükün.
3. **Hücre + kelepçe baskısı**, alt cam yapıştırma, 24 saat kürlenme. Üst camı koymadan önce **kuru delik testi**: hücreye şırıngayla su doldurun, çıkışı parmakla kapatıp 1 dk hafif basınç verin; cep tabanında, oluğun dibinde ve dikenlerin çevresinde ıslaklık olmamalı (2.4).
4. Conta (0,8 mm kordon veya 48 saat kürlenmiş şerit), üst cam, kelepçe. **Sızdırmazlık:** 10 dk akış + kâğıt havlu.
5. **Kabarcık:** hücreyi **dik tutun, çıkış yukarıda** (yalnızca eğmek yetmez: çıkış deliği tavanın 1,1 mm altında, yatay hücrede tavandaki kabarcık çıkamaz). Dik tutulunca uç duvar tavan olur ve delik onun içindedir.
6. **48 saat statik sızıntı** (#56, canlısız), sonunda vidaların sıkılığını kontrol edin (PLA sünmesi).
7. **48 saat Daphnia güvenlik testi** (rehber 04, bölüm 6): PLA ve silikon bekletilmiş su ile kontrol karşılaştırması.
8. Hücre geçerse **kamera tutucusu** (README'deki kontrol listesi), sonra mm/px kalibrasyonu (#53).

## 5. PLA ile basarken

| | PLA | Neden |
|---|---|---|
| Malzeme | **Doğal (renksiz) veya düz renk PLA**; parlayan, metal/karbon/ahşap katkılı, "silk" PLA değil | Katkılar suya geçebilir |
| Sıcaklık | Filament önerisi, üst sınıra yakın (ör. 210–215 °C) | Katman yapışması = su geçirmezlik |
| Doluluk / duvar | %100 / 4 | |
| Fan | İlk 3 katman kapalı, sonra %100 | Diken ve köprüler PLA'da fanla daha iyi |
| Tabla | 60 °C, pürüzsüz yüzey | Alt yüze cam yapışacak |
| Sıcak su | **Kullanmayın.** PLA ~55–60 °C'de yumuşar; temizlik oda sıcaklığında | |
| Silikonun PLA'ya tutunması | Yapıştırma yüzeyini 400 kum zımparayla pürüzlendirip izopropille silin | Silikon düz plastiğe zayıf tutunur |
| Güvenlik | 48 saat bekletme testi PLA için de **zorunlu** | PLA genelde düşük toksisiteli kabul edilir ama katkı ve boyalar bilinmez |

## 6. Değişen dosyalar

- `hardware/flow-cell/flow_cell.py`: `coupon_frame_fit` somun yuvası düzeltmesi, `--slide` seçeneği.
- `hardware/flow-cell/stl/v2/coupon_frame_fit.stl` yeniden üretildi; `stl/v2/slide_76x26/` eklendi (hücre ×2, kelepçe ×2, frame_fit).
- `hardware/flow-cell/audit_v2.py`: bağımsız STL denetimi (CI'da `--strict` ile çalışır).
- `hardware/camera-holder/`: tutucu modeli, STL'ler, önizleme, README.
- `docs/mekanik-entegrasyon.md`, `docs/images/mekanik-yerlesim.png`: tezgâh yerleşim planı.
- `hardware/flow-cell/README.md`, `docs/ekip/04-akis-hucresi.md`: PLA, lam ölçüsü ve numune notları.
