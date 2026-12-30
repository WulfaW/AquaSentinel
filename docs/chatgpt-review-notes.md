# ChatGPT bağımsız inceleme notları (28 Kasım 2026)

> **Arşiv:** Aşağıdakiler Kasım ayındaki öneriler. Mevcut cihazda valf yok. D5 boş, pompa bağlı değil. Güncel durum ve yayın planı için [proje belleğine](../MEMORY.md) bakın.

Kaynak: `docs/chatgpt-review-brief.md` özetini ChatGPT'ye verdik, cevabının ekran görüntülerini (31 adet) bana attın. Bu dosya o cevabı bölüm bölüm özetler, her maddeyi repodaki koda ve belgelerimize karşı kontrol eder ve sonunda yapılacaklar listesini verir.

**Okuma notu.** Önce 31 ekran görüntüsü geldi, onlarda bazı kısımlar eksikti (8.3, 8.4, 3.1'in yarısı, bütçe hesaplayıcısının son satırı ve birkaç ek paragraf). Sonra ChatGPT cevabının tam metni geldi. Eksik kısımlar **bu dosyanın sonundaki 14. bölümde** tamamlandı; ilgili alt bölümlerdeki "bana ulaşmadı" ifadeleri artık geçerli değil.

**Etiketler.** `[KOD]` repodaki kodda ya da belgede doğruladım. `[ÖLÇ]` ölçmeden karar verilemez. `[DOĞRULANMADI]` kanıtım yok.

---

## 0. ChatGPT'nin genel hükmü

- Linux/MCU görev ayrımı: **doğru**. Görüntü işleme ve ağ Linux'ta, fiziksel güvenlik MCU'da kalmalı.
- Heartbeat ve fail-closed yaklaşımı: **doğru, geliştirilmeli**.
- 12 V ortak besleme: uygulanabilir, ölçüm gerekli.
- D4184 modülleri: 3.3 V uyumu doğrulanmalı.
- **Pompa ve valfin konumu: kritik tasarım hatası.**
- 1000 µF kondansatör: tek başına yeterli değil.
- ESP32-CAM: ikinci tercih. UVC USB kamera: birinci tercih.
- PETG akış hücresi: sızdırmazlık ve biyolojik test gerekli.
- Daphnia davranış analizi: kontrollü deneylerle doğrulanmalı.
- Mevcut BOM: güvenlik ve montaj parçaları eksik.
- Mevcut BOM'u olduğu gibi sipariş etmeyi önermiyor.
- **En önemli üç öncelik:** (1) sıvı devresini düzelt, (2) kamerayı gerçek akış hücresiyle test et, (3) Daphnia'nın hücrede sağlıklı yaşadığını doğrula. Bunlar çözülmeden dashboard, Telegram ve Supabase gibi özelliklere daha fazla zaman ayırmamayı söylüyor.

---

## 1. Sıvı devresi (en kritik bulgu)

**ChatGPT diyor:** ALARM'da çıkış valfi kapanıyor ama pompa çalışmaya devam ediyor. Peristaltik pompa pozitif deplasmanlıdır, kapalı çıkışa karşı pompalarsa basınç oluşur. Sonuçlar: cam yapışma noktalarından sızıntı veya camın ayrılması, hortumların bağlantıdan çıkması, Daphnia'nın basınç ve akıştan zarar görmesi, pompanın zorlanıp motor akımının artması, elektroniğin suya temas etmesi.

**Önerilen yerleşim:** Numune → **NC valf (girişte)** → pompa → akış hücresi → atık kabı. ALARM'da pompa durur ve giriş valfi kapanır.

**Önerilen durum makinesi:**

| Durum | Valf | Pompa | Kamera |
|---|---|---|---|
| BOOT | kapalı | kapalı | başlatılıyor |
| READY | kapalı | kapalı | hazır |
| NORMAL | açık | darbeli çalışma | aktif |
| ALARM | kapalı | **kapalı** | aktif |
| FAILSAFE | kapalı | kapalı | mümkünse aktif |
| MAINTENANCE | kontrollü | manuel kontrollü | aktif |

- ALARM'da kamera çalışmaya devam edebilir: hücrede kalan sudaki Daphnia izlenir, yeni numune alınmaz.
- Asıl amaç "kirli suyun tüketiciye ulaşmasını önlerken numune almaya devam etmek" ise numune hattı ile korunan ana su hattı ayrılmalı. Bunu ilk prototip çalıştıktan sonraya bırakıyor.
- Ek önlemler: giriş valfi kapalıyken pompanın çalışmasını engelleyen MCU kilidi, çıkış tıkanmasına karşı düşük basınçlı tahliye, sifon oluşturmayan yerleşim.

**Benim kontrolüm:**
- `[KOD]` `app/sketch/safety.h` içinde `pumpOn()` yalnızca FAILSAFE'te false döndürüyor. ALARM'da pompa çalışıyor (kodda "in ALARM the animals keep getting water" yazıyor). `architecture.md` durum tablosu da aynı: ALARM → valf kapalı, pompa çalışır.
- `[DOKÜMAN BOŞLUĞU]` Valfin hücrenin girişinde mi çıkışında mı olduğu hiçbir dokümanda açık yazmıyor (`bom.md`, `architecture.md`, `flow-cell/README.md`). Bu bir belirsizlik, kendi başına hata sayılmaz.
- **Sonuç: ChatGPT burada haklı.** Valf nerede olursa olsun ALARM'da pompanın çalışması riskli. En az değişiklikle çözüm: ALARM'da `pumpOn()` false dönsün + valf girişe konsun.
- Ödünleşim: ALARM'da pompa durunca hücrede yeni su gelmez. Hayvanlar o suda izlenmeye devam eder, bu kabul edilebilir.

---

## 2. Güç ve elektriksel uyumluluk

### 2.1 USB-C host sorunu (3.1)
- ChatGPT, Arduino'nun resmi dokümanlarında UNO Q VIN/5V ile beslenirken USB host modunun sorun çıkardığına dair bilgi olduğunu söylüyor (kaynak olarak "Force USB Host Mode", "Power Specifications" ve "User Manual" sayfalarını gösteriyor). Paragrafın tamamı bana ulaşmadı.
- **Önerisi:** UNO Q'yu pompayla aynı adaptörden VIN ile değil, **harici güç girişli (PD girişli) USB-C hub** üzerinden besle. Pompa ve valf için **ayrı bir 12 V adaptör** kullan. İki adaptörün pozitif çıkışları birleştirilmemeli, yalnızca GND ortak (yıldız bağlantı).
- Hub seçerken sadece "PD" yazmasına bakma: UNO Q'ya yük altında yeterli 5 V verebilmeli. 27 W adaptör kullanılabilir ama watt değeri uyumluluğu garanti etmez.
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` `architecture.md` bunu zaten açık soru olarak tutuyor ("USB-C port VIN'den beslenirken host modunda kameraya güç veriyor mu? test"), yedek plan olarak PD hub'lı çözüm var. Yani ChatGPT bizim yedek planımızı ana plana yükseltiyor. `[DOĞRULANMADI]` Arduino sayfalarının içeriğini ben okumadım.

### 2.2 12 V 3 A yeterli mi? (3.2)
- Varsayımlarla bütçe: UNO Q + kamera 10 W, valf 0.35 A, pompa kalkış çarpanı 3×. Sonuç: normal çalışma 1.75 A, tahmini kalkış 2.58 A, kalkış payı 0.42 A.
- Pompa nominal 0.417 A, valf hedef <0.5 A, buzzer ≤0.03 A, DS18B20 çok düşük, UNO Q + kamera ölçülmeli, LED panel ayrı besleme.
- **Hüküm:** normalde 3 A makul, ama pompanın gerçek kalkış ve kilitlenme akımı bilinmediği için kesin onay yok. UNO Q USB-C'den ayrı beslenirse 3 A adaptör büyük olasılıkla yeter. Kaliteli 3 A, kötü 5 A'dan iyidir. 5 A adaptöre gerek yok (ölçüm 3 A'yı yeterli gösterirse).
- **Benim kontrolüm:** `[ÖLÇ]` 10 W ve 3× ChatGPT'nin tahmini, ölçülmüş değer değil. Pompanın kalkış akımını multimetreyle ölçmek gerekir.

### 2.3 D4184 MOSFET modülleri 3.3 V ile çalışır mı? (3.3)
- Robotistan modülü 3 V ve 5 V kontrolle uyumlu diyor. Modüldeki transistör AOD4184A ise üreticinin garanti ettiği düşük Rds(on) değerleri 4.5 V ve 10 V gate için verilmiş. İletime geçmek tam açılmak demek değil.
- 0.42–0.5 A yüklerde çalışması muhtemel, ama ölçmeden onaylamıyor.
- **Öneriler:** iki yerine **üç modül** (biri yedek), 3.3 V girişle yük altında drain-source gerilimini ve sıcaklığı ölç, valfi en az bir saat açık tutup ısınma testi yap, pompa kalkışını ve PWM davranışını kontrol et, 10 kΩ pull-down'ları koru, MCU kapalıyken/açılırken/yeniden başlarken yüklerin enerjilenmediğinden emin ol. Doğrudan MOSFET sürülüyorsa 100–220 Ω gate direnci kullanılabilir (modülde zaten olup olmadığına bak). Alternatif olarak 2.5–3.3 V gate'te Rds(on) garantili bir MOSFET ya da 3.3 V girişli gate driver. IRF520 tabanlı modüllerden kaçın.
- **Benim kontrolüm:** `[DOĞRULANMADI]` Modüldeki transistörün tam model adını sayfada görmedim. Yedek modül ucuz (≈52 TL), bence almaya değer.

### 2.4 Flyback diyotları (3.4)
- 1N4007 seyrek anahtarlanan solenoid valf için uygun. **PWM ile sürülen pompa** için daha hızlı ve akım payı yüksek bir diyot öner: SS34 (pompa için tercih edilebilir) ya da 1N5822 (kolay monte edilen alternatif). 1N5819 düşük akımlı hızlı anahtarlama için.
- Diyotun akım ve ters gerilim sınırı gerçek motor kalkış akımına göre kontrol edilmeli.
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` BOM zaten "1N5819 daha iyi ama stokta yok" diyor. Çözüm Robotistan dışından SS34 almak.

### 2.5 1000 µF kondansatör yeterli mi? (3.5)
- Formül C = I·Δt/ΔV. 1 A, 10 ms, 0.5 V düşüş varsayımıyla teorik 20.000 µF çıkıyor, 1000 µF bu koşulda yaklaşık 0.5 ms destekler.
- **Filtreleme önerisi:** 12 V dağıtımında 1000–2200 µF / 25 V elektrolitik, MOSFET besleme hattı yakınında 100 nF seramik, fırçalı DC motor terminallerinde 100 nF seramik, kısa ve burulmuş motor kabloları. Büyük kondansatörleri ölçmeden eklemeyin: adaptör ilk enerjilendiğinde kendi kalkış akımını da üretir.
- **Benim kontrolüm:** 20.000 µF hesabı ChatGPT'nin kendi varsayımlarına bağlı (1 A ek akım, 10 ms) ve gerçekçi değil. Bence doğru yol: 1000–2200 µF + 100 nF + pompayı PWM ile yumuşak kaldırmak + ölçmek. `[ÖLÇ]`

### 2.6 BC337 buzzer sürücüsü (3.6)
- Bağlantı genel olarak uygun. Base–GND arasına 10 kΩ pull-down öner. 1 kΩ taban direnci ~2.5 mA verir, 30 mA'lık buzzer için makul, doyumu kontrol et. Buzzer elektromanyetik tipteyse flyback koruması gerekir. BC337'nin bacak sıralamasını üreticinin datasheet'inden kontrol et.
- UNO Q için yazılan "20 mA" değerini tüm GPIO'larda sürekli güvenli akım sayma: STM32U585'in pin ve toplam akım sınırları geçerli. GPIO yük beslemek için değil, sinyal vermek için kullanılmalı.
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` Tasarım zaten GPIO'dan yalnızca birkaç mA çekiyor, yük transistör ve MOSFET üzerinden. Tek ekleme: base pull-down (BOM'daki 10 kΩ paketi yeter).

### 2.7 DS18B20 ve OneWire riski (3.7)
- DS18B20'nin 3.3 V ve 4.7 kΩ pull-up'ı doğru. Ama UNO Q'nun MCU tarafı Zephyr tabanlı olduğu için klasik OneWire kütüphanesinin aynı çalışacağı garanti değil.
- Seçenekler: DS18B20 (dijital, kolay; OneWire uyumu test edilmeli), 10 kΩ NTC (ucuz, analog; kalibrasyon gerekir), TMP117 I²C (hassas; suya uygun prob tasarımı gerekir).
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` `wiring/README.md` bunu zaten "known risk" olarak yazıyor ve NTC'yi yedek planı yapıyor. Bu madde bizde zaten vardı.

---

## 3. Kamera seçimi

**ChatGPT'nin ölçütü:** Megapiksel değil, optik özellikler ve görüntünün kesintisiz ulaşması önemli.

| Seçenek | Yorum |
|---|---|
| **M12 lensli UVC USB kamera** | Teknik açıdan **birinci tercih**: değiştirilebilir lens, manuel odak, Linux kamera kontrolleri, kablolu aktarım. Dezavantaj: fiyat ve tedarik süresi. |
| UVC USB mikroskop | Manuel odak, yakın mesafe avantajı. Ama 40 mm genişlikteki hücreyi tam görüp göremediği doğrulanmalı; aşırı büyütme, gerçek çözünürlük ve görüş alanı belirsiz. |
| Manuel odaklı USB webcam (+ makro lens) | **En iyi ekonomik alternatif**, lens ayarlanabiliyorsa. Pozlama kontrolü ve minimum odak mesafesi modele bağlı. |
| ESP32-CAM + OV5640 | Voucher ile alınabilmesi büyük avantaj. Ek yazılım, Wi-Fi ve ayrı güç yönetimi gerekir. Görüntü aktarımındaki her kesinti güvenlik sistemini etkiler. |
| Raspberry Pi Camera Module | UNO Q'da yüksek hızlı kamera bağlantıları olsa da doğrudan çalışması garanti değil; adaptör, pin uyumu ve sürücü riski, teslim tarihine uygun değil. |
| Mevcut telefon + DroidCam | Şimdilik biyolojik deneylere ve yazılıma başlamak için yeterli, nihai kamera gelene kadar kullanılmalı. |

Karşılaştırma tablosu (ESP32-CAM / M12 UVC / USB mikroskop / webcam+makro): kablolu aktarım Hayır* / Evet / Evet / Evet; yakın odak modele bağlı / çok uygun / çok uygun / modele bağlı; görüş alanı kontrolü orta / çok iyi / orta / orta; Wi-Fi bağımlılığı var / yok / yok / yok; ek yazılım ihtiyacı yüksek / düşük / düşük / düşük; voucher ile alınabilme evet / belirsiz / belirsiz / modele bağlı. (*ESP32-CAM'in MJPEG mimarisi açısından.)

**4.1 Hücre için optik gereksinim.** 40 × 15 mm görüntüleme odası için hedef görüş alanı yaklaşık **45–50 mm genişlik**. 50 mm ve 960 px ile:

| Büyüklük | Piksel |
|---|---|
| ölçek | ≈0.052 mm/px |
| 1 mm Daphnia | ≈19 px |
| 2 mm | ≈38 px |
| 3 mm | ≈58 px |

Bu, şu anki birkaç pikselllik lekelerden çok daha iyi takip imkânı demek, ama hesap odak düzlemindeki ideal geometrik ölçektir (bulanıklık ve lens bozulması yok). **Şu anki `mm_per_px=0.25` değerini yeni kameraya taşıma**, kamera ve hücre sabitlenince hücreyle aynı düzlemde bir cetvelle yeniden kalibre et.

**4.2 Lens.** M12 lensli kamerada sensör boyutuna göre yaklaşık 6–12 mm odak uzaklığına bakılmalı. Örnek: 1/2.8″ sensörde ~70 mm çalışma mesafesinde 40–50 mm görüş alanı için ~8 mm civarı bir lens başlangıç noktası. Ama odak uzaklığı tek başına yeterli değil: satıcıdan yakın odak mesafesini ve o mesafedeki gerçek görüş alanını mutlaka iste.

**4.3 ChatGPT'nin baktığı ürünler:**

| Ürün | Sayfada görülen | Karar |
|---|---|---|
| Arducam B0438 (SAMM Market) | 5.080,66 TL, stokta yok | Pahalı, mevcut lens geniş açılı |
| Arducam B0468 (AREMAK) | Sipariş üzerine tedarik, teklif gerekli | Teknik olarak iyi aday, teslim süresi belirsiz |
| ESP32-CAM OV5640 (Robotistan) | 1.011,68 TL, sepete eklenebilir | Ekonomik yedek |

B0468: 2 MP, 30 FPS, M12 lens bağlantısı, manuel odak, MJPEG. İhtiyaca yakın ama 5–10 cm'de istenen görüş alanını verdiği ve UNO Q ile uyumu fiziksel olarak doğrulanmadı. ChatGPT açıkça şunu yazıyor: "Stokta, uygun fiyatlı ve tüm optik gereksinimleri doğrulanmış bir UVC kamera bulamadım." Sadece ürün adında 1080p ya da mikroskop yazıyor diye kesin alım önerisi vermiyor.

**4.4 ESP32-CAM alınırsa:** Robotistan sayfası besleme için 5 V ve 2 A belirtiyor, yani yalnızca FTDI'dan besleyerek güvenilir sürekli yayın beklenemez. Gerekli ek koşullar: kararlı 5 V besleme, programlayıcıda 3.3 V UART seviyesi, yakın odak için ayarlanabilir lens, otomatik pozlama ve beyaz dengesinin yazılımdan sabitlenmesi, sabit IP ya da DHCP rezervasyonu, akış koptuğunda otomatik yeniden bağlanma, tekrarlanan/eski görüntülerin tespiti, en az 24 saat kesintisiz yayın testi. OV5640'ın 5 MP olması ESP32'nin bu çözünürlükte yüksek FPS ile kesintisiz video verebileceği anlamına gelmez.

**4.5 Aydınlatma.** A5 tracing pad kullanılabilir ama şart değil: görüntüleme alanı yalnızca 40 × 15 mm olduğundan küçük bir LED panel ve difüzör de yeterli olabilir. Düzenek: üstte sabit kamera, ortada yatay akış hücresi, altta difüzör ve homojen LED. Mat siyah karton ya da PETG bir kabin dış ışığı ve cam yansımasını azaltır. Tracing pad'in kendi PWM titremesi olabilir (ayrı USB adaptörü motor etkisini azaltır, titremeyi ortadan kaldırmaz). Daphnia ışığa tepki verdiği için aydınlatma şiddeti ve süresi deneyin sabit değişkenlerinden biri olmalı.

**Benim kontrolüm / kararım:**
- `[DOĞRULANMADI]` ChatGPT de stokta doğrulanmış uygun UVC kamera bulamadı, yani bizim BOM'daki durumla aynı.
- ESP32-CAM'in OV5640'lı sürümü ChatGPT'ye göre de ancak "yakın odak ve yayın güvenilirliği doğrulanırsa" yedek. Benim önceki "al ve dene" önerimden daha temkinli, ve bence doğru.
- Önerilen yol: telefonla devam + paralel UVC ara + 5 Aralık'ta bulunamazsa ESP32-CAM'e dön (aşağıda "Kamera kararı").

---

## 4. Akış hücresi ve biyolojik riskler

ChatGPT bu bölümü "yarışma takvimi açısından donanımdan daha önemli" olarak işaretliyor.

### 4.1 Pompa debisi
- Görüntüleme odası: 40 × 15 × 4 mm = 2400 mm³ = **2.4 mL**, plenumlarla ≈3 mL.
- 80 mL/dk'da **3 saniye** çalışan pompa ≈**4 mL** su verir. Bu, tek darbede hücre hacminin %133'ü. Yani her darbe hücreyi tamamen yıkar.
- **Öneri:** daha düşük bir PWM ya da yaklaşık **1 saniyelik darbe** ile başla. Durdurduktan sonra 5–10 saniyelik **durulma süresi** deneyle belirle. CUSUM'a yalnızca akışın etkisinin azaldığı geçerli ölçüm pencerelerini ver (örnek zamanlama: 0–1 sn pompa, 1–11 sn durulma, 11–60 sn davranış ölçümü; ChatGPT bunun doğrulanmış biyolojik parametre olmadığını söylüyor).
- Çok düşük PWM'de motor dönmeyip yüksek akım çekebilir, PWM yüzdesini doğrudan debi yüzdesi sayma.
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` `flow-cell/README.md` bu sorunu zaten biliyor (80 mL/dk hücreyi 2 sn'de değiştirir) ama örnek ayar olarak 3 sn/60 sn veriyor, bu da 4 mL demek. `main.py` varsayılanında `pump_on_s` **None**, yani varsayılan **sürekli pompa**. Pompa penceresini ölçüm dışı bırakan kod görmedim `[KOD: bulunamadı]`.

### 4.2 Hücrede eksik mekanik parçalar

| Parça | Amaç | Öncelik |
|---|---|---|
| Silikon conta | Cam–PETG sızdırmazlığı | Kritik |
| M3 vida, somun, pul | Üst camın sökülebilir montajı | Kritik |
| Baskı çerçevesi | Cam üzerindeki kuvveti dağıtmak | Kritik |
| Hortum kelepçeleri | Hortumun çıkmasını engellemek | Kritik |
| T bağlantı ve düşük basınç tahliyesi | Tıkanma koruması | Kritik |
| Kabarcık tutucu | Hava kabarcıklarını hücreden uzaklaştırmak | Yüksek |
| Yedek file | Tıkanma ve bakım | Yüksek |
| Numune kabı | Kontrollü su girişi | Kritik |
| Atık su kabı | Güvenli su çıkışı | Kritik |
| Sızıntı toplama tepsisi | Elektroniği sudan korumak | Kritik |
| Kamera sabitleme aparatı | Odak ve kalibrasyonu korumak | Kritik |
| Mat siyah kabin | Sabit aydınlatma | Yüksek |

### 4.3 Daphnia sağlığı ve yanlış alarm kaynakları

| Değişken | Olası etkisi |
|---|---|
| Düşük çözünmüş oksijen | Hareket azalması |
| Sıcaklık değişimi | Yüzme hızında değişim |
| Açlık | Davranış değişikliği |
| Işık değişimi | Yönelim ve yüzme davranışı |
| Pompa akışı | Pasif sürüklenme |
| Kabarcıklar | Yanlış takip ve fiziksel stres |
| Tür veya yaş farklılığı | Baseline değişimi |
| Fileye sıkışma | Aktif hayvan oranının düşmesi |
| Silikon veya baskı malzemesinden salınım | Organizmanın strese girmesi |

- OECD Daphnia akut toksisite rehberi pH ve çözünmüş oksijen ölçümü de ister, sadece sıcaklık yetmez. Bütçe izin veriyorsa pH ve çözünmüş oksijen ölçer al ya da üniversite laboratuvarından ödünç al. Pahalı sürekli problar şart değil.
- **İlk aşamada yapılacaklar:** ana kültürü deney hücresinden ayrı tut; aynı tür ve benzer yaş/boyutta birey kullan; silikonun tamamen kürlenmesini bekle ve hücreyi önceden durula; temiz suda kontrol deneyi yap; az sayıda yetişkinle başla ve canlı yoğunluğunu deneyle belirle; hücre içinde uzun süreli sağlıklı yaşamı doğrula; ALARM sonrası canlıları hücrede uzun süre kapalı bırakma, güvenli bakım prosedürü yaz.
- **Tür:** D. magna olduğundan emin değilsen sunumda şimdilik **"Daphnia sp."** yaz. (Ben de aynı şeyi söylemiştim.)
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` roadmap'te 48 saatlik PETG/silikon soak testi ve baseline koşuları var, yani bu uyarıların çoğu zaten planda. Eksik olan: pH/çözünmüş oksijen ölçümü ve "ALARM sonrası hayvan bakım prosedürü".

---

## 5. Güvenlik ve montaj malzemeleri (BOM'da eksik olanlar)

ChatGPT'nin "mevcut BOM'daki en önemli eksiklik" dediği liste:

| Malzeme | Adet | Neden |
|---|---|---|
| DC sigorta yuvası | 1–3 | Ana besleme ve yük kolları |
| Uygun DC sigorta | birkaç | Akım ölçümünden sonra seçilmeli |
| Ana açma/kapama anahtarı | 1 | 12 V DC yük akımına uygun |
| **Acil durdurma anahtarı** | 1 | Pompa ve valf enerjisini fiziksel olarak keser |
| Vidalı klemens / dağıtım terminali | 3–5 | Güç bağlantıları |
| 0,5–0,75 mm² kablo | 2–3 m | Pompa, valf, adaptör |
| Makaron seti | 1 | Açık bağlantıların yalıtımı |
| Delikli pertinaks | 1–2 | Nihai sürücü devresi |
| Elektronik muhafaza kutusu | 1 | Sıçrama koruması |
| Kablo rakoru | 4–6 | Muhafaza kablo girişleri |
| Ters polarite koruması | 1 | Hatalı güç bağlantısına karşı |
| **Sızıntı sensörü** | 1 | MCU üzerinden doğrudan durdurma |
| 100 nF kondansatör | 5 | Motor ve güç filtreleme |
| 1000–2200 µF / 25 V | 2–3 | Güç filtreleme |
| Multimetre | 1 | Gerilim, akım, bağlantı kontrolü |

- **Sızıntı sensörü doğrudan MCU'ya bağlanmalı.** Sızıntıda Linux'a danışmadan pompayı durdurup valfi kapatmalı.
- Elektronik muhafaza su seviyesinin üstünde ve hortum bağlantılarından uzakta olmalı. Adaptörlerin 230 V tarafı ıslak bölgeden uzak tutulmalı, kaçak akım korumalı priz kullanılmalı, kablolarda damlama halkası (aşağı sarkan U) bırakılmalı.
- Breadboard geliştirme için tamam, ama nihai gösterimde güç ve güvenlik devresinde kullanılmamalı (titreşim, gevşek bağlantı).
- **Benim kontrolüm:** sigorta, şalter/acil durdurma, klemens, numune/atık kabı, tepsi, kamera tutucu BOM'da gerçekten yok `[KOD/DOKÜMAN]`. Sızıntı sensörü güzel ama zorunlu değil; ilk prototipte tepsi ve dikkatli test yeterli olabilir, bu bir tercih. Ters polarite koruması için basit bir diyot ya da hazır jack yeterli olabilir.

---

## 6. Valf

**Gereksinimler:** normalde kapalı (NC), doğrudan etkili (0 bar minimum fark), sürekli enerjiye uygun (%100 ED), su ile uyumlu malzeme, tercihen plastik akış yolu, bobin akımı tercihen ≤0.5 A, küçük çaplı hortumla kullanılabilir bağlantı.

| Ürün | Durum | Karar |
|---|---|---|
| DSF2-A / DSF200-A (Ankarobot, Motorobit) | 153 TL ama stokta yok. Güç ve akım değerleri tutarlı değil; doğrudan etkili ve sürekli çalışma ayrıca doğrulanmalı | Aday ama stok yok |
| Tork S1015 12 V DC (Supomp) | Doğrudan etkili, NC, 0–3 bar, **4.120,58 TL**. Pirinç ve bakır içeren yapı | Biyolojik deney için tercih etmezdi: pahalı, metal, bobin akımı doğrulanmamış |
| **NC pinch (hortum sıkıştırmalı) valf** | Su hortumun içinden geçer, valf mekanizmasına değmez: metal salınımı ve kontaminasyon riski düşük. 3 mm iç / 5 mm dış çaplı hortuma uygun NC model bulunursa iyi seçenek | Kesin ürün yok; stok ve fiyat doğrulanmadı |

- Pinch valf için kontrol listesi: enerjisizken gerçekten kapanıyor mu, hortumu tamamen sıkıyor mu, sürekli çalışmaya uygun mu, bobin akımı ne.
- Standart hobi servosuyla yapılan hortum sıkıştırma mekanizmasını **tek güvenlik valfi olarak önermiyor**.
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` BOM'daki "plastik gövde, gıda sınıfı" şartı bu uyarıyla uyumlu. Valf hâlâ sipariş edilemeyen tek kritik parça.

---

## 7. Yazılım ve MCU güvenlik mimarisi

### 7.1 Heartbeat "geçerlilik" taşımalı (8.1)
ChatGPT, heartbeat'i "Linux çalışıyor" mesajından çıkarıp geçerlilik raporuna çevirmeyi öneriyor. Örnek yük (256 bayt sınırının altında):

```json
{ "seq": 1842, "frame_age_ms": 120, "vision_ok": true,
  "tracking_ok": true, "baseline_ok": true, "alarm": false }
```

MCU mesajı kendi monotonik saatine göre değerlendirmeli. Sıra numarası ilerlemiyorsa ya da geçerli görüntü işleme yapılmıyorsa heartbeat "güvenli çalışma izi" sayılmamalı. Akış: Kamera (yeni kare + zaman damgası) → Linux/OpenCV (görüntü kalitesi → takip → CUSUM) → geçerlilik kontrollü heartbeat (Bridge/RPC) → STM32 MCU (watchdog + heartbeat + alarm kilidi + sızıntı kontrolü) → güvenli çalışma (valf açık, darbeli pompa) veya hata/alarm (valf kapalı, pompa kapalı).

**Benim kontrolüm:** `[KOD]` `main.py` heartbeat'i yalnızca `Bridge.call("heartbeat")` ile yolluyor, yük yok, sıra numarası yok. Kör kalınca (`monitor_lost`) heartbeat'i hiç yollamayarak MCU'nun valfi kapatmasını sağlıyor. Donmuş/tekrarlayan karenin `monitor_lost`'u tetikleyip tetiklemediğini görmedim `[DOĞRULANMADI]`. Öneri mantıklı, ama MCU'ya veri taşıyan bir arayüz değişikliği demek (Bridge çağrısına parametre eklemek).

### 7.2 Kamera kaybında gerçek kapanma süresi (8.2)
Mevcut: kamera görüntüsü 30 sn gelmezse heartbeat durur, MCU 10 sn daha bekler → **≈40 sn** (az hayvan görününce ≈**70 sn**).

| Parametre | Mevcut | Önerilen başlangıç |
|---|---|---|
| Heartbeat periyodu | 2 sn | 1–2 sn |
| MCU heartbeat zaman aşımı | 10 sn | 5–6 sn |
| Kamera görüntüsü kaybı | 30 sn | 3–5 sn |
| Yetersiz geçerli hayvan takibi | 60 sn | 15–30 sn (deneysel) |
| MCU watchdog | belirtilmemiş | 1–2 sn, uyumluluk testiyle |

**Benim kontrolüm:** `[KOD]` mevcut değerler (30 / 60 / 10 sn) doğru okunmuş (`main.py`: `blind_timeout_s=30`, `no_animals_timeout_s=60`; `safety.h`: `HEARTBEAT_TIMEOUT_MS=10000`). 3–5 sn kamera kaybı, Wi-Fi kameralarda (DroidCam/ESP32-CAM) kısa kopmalarda yanlış kapanma üretir. Bence Wi-Fi kamerada ~10–15 sn, USB kamerada 3–5 sn. Hayvan sayısı eşiğini (15–30 sn) deneyle belirlemek mantıklı. `[ÖLÇ]`

### 7.3 CUSUM ve takip algoritması (8.5)
ChatGPT CUSUM'u mantıklı buluyor ama kirlenmenin yalnızca hareketi azaltacağını varsaymamamızı söylüyor: bazı stres koşullarında önce hareket artışı görülebilir. Öneriler:
1. Pozitif ve negatif sapmayı ayrı izleyen **çift yönlü** CUSUM.
2. Pompa çalışırken ve hemen sonrasındaki verileri geçersiz say.
3. ALARM sırasında baseline güncellemesini durdur.
4. Hayvan sayısı ve takip güvenilirliğini ayrı metrik olarak kullan.
5. Maksimum eşleştirme mesafesini gerçek geçen süreye göre ayarla.
6. Kamera kaybını toksisite alarmından farklı bir hata koduyla göster.

"Mevcut %72 yanlış alarm oranı, henüz CUSUM eşiklerinin değil, görüntü segmentasyonu ve veri kalitesinin çözülmesi gerektiğini gösteriyor."

**Benim kontrolüm:**
- `[KOD]` 1: `anomaly.py` zaten çift yönlü CUSUM (`architecture.md` "two-sided CUSUM"; "speed up"/"speed down" nedenleri kayıtlarda görünüyor).
- `[KOD]` 3: baseline yalnızca kanıt düşükken (`calm_score`) öğreniyor ve ALARM kilitliyken (`latched`) tutuluyor, yani büyük ölçüde zaten var.
- `[KOD]` 5: izleyici eşleştirme sınırını zaman damgasına göre ölçüyor (`track.py`: `gate = max_speed * dt`), yani var.
- 2 ve 6 için kodda karşılık görmedim `[KOD: bulunamadı]`.
- **72 % yorumu bizim bu gün bulduğumuzla örtüşüyor:** sorun renk/segmentasyondu, renk modunu bu yüzden ekledik (bkz. `memory/aquasentinel-camera-tuning`). Yeni algılamayla temiz su baseline'ı ve yanlış alarm oranı henüz ölçülmedi, 1 saatlik ölçüm sonucu bekleniyor.

---

## 8. Nihai BOM (ChatGPT'nin hali)

### A. Robotistan'dan alınacak temel parçalar (fiyatlar ChatGPT'nin sayfalardan okuduğu veya bizim verdiğimiz)

| Malzeme | Adet | TL |
|---|---|---|
| 12 V NKP-DC-S10 pompa | 1 | 426,11 |
| D4184 MOSFET modülü | **3** | 155,55 |
| 1N4007 diyot | paket | 0,93 |
| DC jack | 1 | 9,88 |
| DS18B20 su geçirmez | 1 | 69,13 |
| 4.7 kΩ, 1 kΩ, 10 kΩ dirençler | paket | 0,75 |
| Aktif buzzer | 1 | 12,35 |
| Reset butonu | 1 | 11,11 |
| BC337 | 1 | 4,32 |
| 1000 µF kondansatör | **3** | 27,78 |
| Breadboard | 1 | 57,71 |
| Jumper kablo seti | 1 | 56,17 |
| **Ara toplam** | | **831,79** |

- Pompa ve MOSFET fiyatlarını ürün sayfalarından kontrol etmiş. Robotistan pompanın 12 V, 5 W, en az 80 mL/dk olduğunu doğruluyor, **ama marka alanında GROTHEN yazıyor**; Kamoer olduğu varsayımıyla kesin sipariş verme. Diğer küçük parçalar için bizim fiyatlarımız korunmuş.
- **Benim kontrolüm:** `[DOĞRULANMADI]` BOM'umuz "Kamoer NKP-DC-S10" diyordu. Ürün kodu Kamoer'in kodu ama sayfa başka marka diyor. Özellikler tutuyor; sipariş öncesi hortum çapının (3/5 mm) ve debinin sayfada yazdığına bakmak yeterli.

### B. Robotistan sepetine eklenecek güvenlik ve montaj parçaları (**tahmini** bütçe, stok/fiyat doğrulanmadı)

| Malzeme | TL |
|---|---|
| 1N5822/SS34 diyotlar ve seramik kondansatörler | 20–50 |
| Yedek NTC ve hassas dirençler | 30–80 |
| Sigorta ve yuvaları | 50–120 |
| Anahtar ve acil durdurma butonu | 100–200 |
| Klemens, kablo ve makaron | 100–200 |
| Delikli pertinaks | 30–70 |
| Muhafaza kutusu ve kablo rakorları | 150–300 |
| Sızıntı sensörü | 30–80 |
| Ek bütçe | 510–1.100 |
| **A + B toplamı** | **1.342–1.932** |

Çekten kalan tutarı şu sırayla değerlendirmeyi öneriyor: güç girişli USB-C hub, kaliteli USB-C adaptör, ölçüm cihazı, yedek pompa ya da gerekirse filament.

### C. Robotistan dışında aranacak parçalar (**doğrulanmamış** tahmin)

| Malzeme | TL |
|---|---|
| 12 V NC, 0 bar valf | 250–700* |
| Kaliteli 12 V 3 A adaptör | 300–500 |
| Ekonomik UVC kamera / ayarlanabilir webcam | 700–1.800* |
| M12 veya makro lens | 150–400 |
| Güç girişli USB-C hub | 400–800 |
| USB-C güç adaptörü | 300–600 |
| Küçük LED panel / A5 tracing pad | 150–350 |
| Silikon hortum, bağlantılar, kelepçeler | 150–300 |
| Akvaryum silikonu ve conta | 100–250 |
| 200 µm file | 50–150 |
| Camlar, M3 vida, somun, pul | 80–200 |
| Numune, atık kabı ve sızıntı tepsisi | 80–200 |
| Basınç tahliye ve kabarcık tutucu parçaları | 100–300 |
| **Toplam tahmini dış alım** | **2.810–6.550** |

\*Kamera ve valf için bunlar doğrulanmış satış fiyatı değil, ekonomik muadil bulunursa hedeflenecek bütçeler. Bulunamazsa maliyet ciddi artar.

### D. Toplam bütçe

- Robotistan temel + güvenlik: 1.342–1.932 TL; dış alım: 2.810–6.550 TL → **toplam brüt planlama bütçesi 4.152–8.482 TL**.
- Hariç: filament, kargo, canlı kültür bakım malzemeleri, ödünç alınamayan laboratuvar ölçüm cihazları.
- Net bütçe hesaplayıcısı (örnek girdi: Robotistan 1.900, dış alım 4.000, çek 2.500, +744 TL filament): brüt 5.900, kullanılabilir çek −1.900, kullanılmayan çek 600 TL; cepten çıkacak tutar satırı bana ulaşmadı.

### E. Almaktan vazgeçilebilecekler

| Parça | Karar |
|---|---|
| 744 TL PETG filament | Ekipte varsa ya da birkaç baskı yaptırılabiliyorsa alma |
| ESP32-CAM ve FTDI | UVC çözümü sağlanırsa alma |
| A5 tracing pad | Küçük homojen LED panel yeterliyse alma |
| 12 MP / 4K kamera | Gereksiz, 2 MP yeterli olabilir |
| Raspberry Pi kamera adaptörleri | Zaman ve uyumluluk riski, alma |
| Ek LCD/OLED ekran | UNO Q LED matrisi yeterli |
| Standart YF-S402C debimetre | Debi aralığı projeye uygun değil |
| 5 A adaptör | Ayrı besleme ve kalkış ölçümleri 3 A'yı yeterli gösteriyorsa gereksiz |
| Ek geliştirme kartı | UNO Q'nun MCU'su yeterli |

**Benim değerlendirmem:** Dış alım aralığı (2.810–6.550 TL) ChatGPT'nin tahmini ve geniş, çünkü valf ve kamera belirsiz. Gerçek bütçeyi valf ve kamera fiyatları netleşince hesaplamak lazım.

---

## 9. Takvim ve kontrol listesi

ChatGPT'nin takvimi (28 Kasım itibarıyla teslime 32 gün; kritik yol: biyoloji, optik ve fiziksel güvenlik):

| Tarih | İş |
|---|---|
| **28–30 Kas** | Pompa, MOSFET, sensör ve elektronik parçaları sipariş et; NC valfin stok ve teknik özelliklerini doğrula; mevcut webcam/telefonu gerçek hücre boyutuyla test et; akış hücresi CAD tasarımını düzelt; Daphnia kültürünü ayrı ortamda korumaya başla |
| **1–7 Ara** | 3.5 / 4 / 5 mm hücre varyantlarını test et; canlı olmadan sızıntı ve debi testi; UNO Q USB host ve kamera kontrolleri; MOSFET ve pompa kalkış akımını ölç |
| **8–14 Ara** | Nihai kamerayı sabitle ve kalibre et; sabit aydınlatmayı oluştur; MCU watchdog ve alarm kilidini tamamla; temiz su baseline deneylerini başlat |
| **15–21 Ara** | Temiz suda tekrarlanabilir davranış verisi; pompa darbelerinin davranışa etkisini ölç; CUSUM eşiklerini geçerli verilerle ayarla; kontrollü deneylerle anomali tespitini değerlendir |
| **22–26 Ara** | 24 saat kesintisiz çalışma; kamera ve Wi-Fi bağlantı kaybı; elektrik kesintisi ve MCU reset; fiziksel acil durdurma testi |
| **27–30 Ara** | Devre şeması ve nihai BOM; GitHub kodu ve kurulum açıklaması; demo videosu; Project Hub yayın ve başvuru |

(Gantt'ta: sipariş/tedarik ve akış hücresi ~28 Kas–5 Ara; Daphnia kültürü tüm dönem; elektrik montajı ~2–10 Ara; kamera/kalibrasyon ~30 Kas–10 Ara; biyolojik deneyler ~11–24 Ara; hata/dayanım ~20–27 Ara; video ve yayın ~25–30 Ara. Tedarik gecikmesi için sınırlı pay bırakılmış.)

**Benim kontrolüm:** Bizim `docs/roadmap.md` ile uyumlu, ama **biz haftalar önce planladığımız hâlde donanım hâlâ sipariş edilmedi**; bu takvimde de "sipariş 28–30 Kas" ilk iş. Takvim gecikmeye çok az pay bırakıyor.

---

## 10. Prototip kabul testleri

ChatGPT şunu açıkça söylüyor: "Bu testlerin hiçbirini henüz fiziksel cihaz üzerinde gerçekleştirmediğim için mevcut sistemi teknik olarak doğrulanmış kabul etmiyorum."

| Test | Beklenen sonuç |
|---|---|
| İlk enerji verildiğinde | Pompa kapalı, valf kapalı |
| Linux uygulaması sonlandırıldığında | MCU güvenli duruma geçer |
| Kamera kablosu çıkarıldığında | Valf ve pompa kapanır |
| Kamera görüntüsü dondurğunda | Geçersiz görüntü tespit edilir |
| İnternet kesildiğinde | Yerel analiz çalışır, veriler SQLite'ta saklanır |
| Supabase bağlantısı kesildiğinde | Su kontrolü etkilenmez |
| MCU yeniden başlatıldığında | Valf açık kalmaz |
| 12 V besleme kesildiğinde | NC valf kapanır |
| Elektrik geri geldiğinde | İnsan onayı olmadan açılmaz |
| Hücrede sızıntı olduğunda | MCU pompayı ve valfi kapatır |
| Çıkış hortumu tıkandığında | Basınç güvenli şekilde sınırlanır |
| Pompa çalışmaya başladığında | UNO Q resetlenmez |
| Pompa durduktan sonra | Suyun hareketi yanlış toksisite alarmı oluşturmaz |
| Temiz suda uzun süre çalışırken | Düşük ve ölçülmüş yanlış alarm oranı |

**Benim kontrolüm:** `[KOD/DOKÜMAN]` ilk iki ve MCU yeniden başlatma maddesi tasarımda var (FAILSAFE'te açılış, insan onayı olmadan açılmama, heartbeat zaman aşımı). Bunlar yazılım olarak doğru görünüyor ama fiziksel olarak test edilmedi. Şunlar henüz hiç yok: sızıntı testi, tıkanma/basınç testi, donmuş kare testi, elektrik kesintisi testi, 24 saat dayanım testi.

---

## 11. ChatGPT'nin nihai önerisi

- **İşlemci:** Arduino UNO Q 4 GB (Linux görüntü işleme + STM32 güvenlik kontrolü).
- **Kamera:** manuel odaklı 1080p UVC kamera, 45–50 mm görüş alanı, tercihen MJPEG 30 FPS.
- **Pompa:** NKP-DC-S10 12 V, ölçülmüş debide darbeli çalışma.
- **Valf:** 12 V NC doğrudan etkili ya da pinch valf, **giriş hattında**, ALARM'da pompayla birlikte kapanır.
- **Güç mimarisi:** USB-C beslemeli hub + ayrı 12 V 3 A adaptör, ortak sinyal GND, ayrı güç kolları.
- **Optik:** homojen LED arka aydınlatma, mat siyah kabin ve sabit kamera tutucu.

**Kamera kararı (ChatGPT'nin sözleriyle özet):** İlk aşamada mevcut telefonla çalışmaya devam et. Paralel olarak manuel odaklı ekonomik bir UVC webcam ya da M12 lensli kamera ara. Uygun kamera kısa sürede bulunursa USB mimarisini kullan. **5 Aralık'a kadar** uygun ürün bulunamazsa ESP32-CAM OV5640'ı, yakın odak ve yayın güvenilirliği doğrulanmak şartıyla bütçeye uygun yedek çözüm olarak değerlendir. Hediye çekini sırf tamamını harcamak için ESP32-CAM'e yatırma: önce güvenlik, güç, montaj ve ölçüm malzemelerindeki eksikleri gider.

**Projenin yenilikçi tarafı** (ChatGPT'ye göre): yalnızca Daphnia'yı kamerayla izlemek değil, biyolojik bir sensörden gelen veriyi Linux tarafında işleyip karar vermek ve MCU tarafında fiziksel su kontrolünü bağımsız yapmak.

**30 Aralık hedefi:** Çok özellikli bir dashboard değil, **temiz suda kararlı ölçüm yapan, davranış sapmasını tespit eden, hata durumunda otomatik suyu kesen ve kendiliğinden yeniden açılmayan bir prototip**.

---

## 12. Yapılacaklar (öncelik sırasıyla)

**A. Hemen, kod (ben yapabilirim, testlerle):**
1. ALARM'da pompayı durdur (`safety.h` `pumpOn()`), `test_safety.cpp` ve durum tablosunu güncelle. Valfin hücre girişinde olduğunu `architecture.md` ve `flow-cell/README.md`'ye yaz.
2. Heartbeat'e geçerlilik ekle (seq, frame_age_ms, vision_ok) ve MCU tarafında kontrol et. Donmuş kare testini yaz.
3. Kamera kaybı süresini kısalt (Wi-Fi kamerada ~10–15 sn, USB'de 3–5 sn), hayvan sayısı eşiğini deneyle belirle. Kamera kaybını toksisite alarmından ayrı bir hata koduyla göster.
4. Pompa penceresini ölçüm dışı bırak (darbe + durulma). Pompa varsayılanını "sürekli" yerine kısa darbeye çevir ve örnek ayarı (3 sn/60 sn) 1 sn'ye düşür.
5. **(14. bölümden)** Donanımsal watchdog (STM32 IWDG) ekle: MCU döngüsü donarsa çıkışlar kapansın. Uzaktan reset akışını gözden geçir: dashboard reseti valfi doğrudan açmasın, READY'ye alsın; açma fiziksel butonla (karar gerek). DS18B20 için CRC ve mantıksız değer kontrolünü ekle.

**B. Sipariş ve BOM (v3):**
5. BOM'u v3'e güncelle: 3. D4184, SS34/1N5822, 100 nF, sigorta, şalter/acil durdurma, klemens, 0.5–0.75 mm² kablo, numune/atık kabı, sızıntı tepsisi, kamera tutucu; (ESP32-CAM kalırsa) ayrı 5 V 2 A besleme.
6. Pompa için Robotistan sayfasındaki hortum çapı ve debiyi doğrula (marka GROTHEN).
7. **Valf kararı:** doğrudan etkili plastik NC valf mı, NC pinch valf mi? Stok/fiyat araştırması gerekiyor.
8. **Kamera kararı:** telefonla devam, UVC webcam/M12 ara, 5 Aralık'ta bulunmazsa ESP32-CAM.

**C. Ölçümler (donanım gelince):**
9. Pompa kalkış akımı ve 12 V rayı düşüşü, D4184'ün 3.3 V gate'te ısınması, valf ısınma testi.
10. UNO Q USB-C host + kamera + VIN testi (ya da hub çözümü).
11. Hücre sızıntı/debi testi (canlı olmadan), 3.5/4/5 mm derinlik karşılaştırması.
12. Hücrede Daphnia sağlığı, temiz su baseline'ı ve yanlış alarm oranı.

**D. Biyoloji:**
13. Türü doğrula (satıcı bilgisi ya da makro fotoğrafla uzman). Doğrulanana kadar "Daphnia sp.".
14. pH ve çözünmüş oksijen ölçümü için ödünç cihaz ayarla.
15. ALARM sonrası hayvan bakım prosedürü yaz.

---

## 14. Tam metinden tamamlanan kısımlar (ekran görüntülerinde eksik olanlar)

**14.1 USB-C host sorunu (3.1, tam hali).** ChatGPT'ye göre Arduino'nun resmî dokümanında şu bilgi var: UNO Q **VIN veya 5V pini üzerinden beslendiğinde USB host modu otomatik etkinleşmeyebiliyor**. PMIC USB bağlantısını algılamadığı için VBUS hattına güç vermiyor ve USB çevre birimleri (kamera) tanınmayabiliyor. Arduino bunun için ayrıca bir "Force USB Host Mode" rehberi yayımlamış. ChatGPT "bu teorik değil, bilinen bir davranış" diyor ve şu kaynakları veriyor: *Force USB Host Mode*, *Power Specifications*, *User Manual* (docs.arduino.cc). Ayrıca Arduino'nun kendi USB kamera kılavuzunun da güç girişli hub öngördüğünü söylüyor.
- **Benim kontrolüm:** `[DOĞRULANMADI]` Arduino sayfalarını ben okumadım. Bizim `architecture.md` aynı riski "açık soru" olarak tutuyordu, şimdi bir resmî kaynağa dayanıyor gibi. Test edilecek: UNO Q'yu VIN'den beslerken USB kamera tanınıyor mu. Tanınmazsa ChatGPT'nin hub çözümüne geç (BOM'daki fallback). Telefon/ESP32-CAM Wi-Fi ile çalıştığı için bu sorun şu an görünmüyor.

**14.2 Flyback diyotu ve valf kapanma süresi (3.4 eki).** Valfte flyback diyotu bobinin enerjisini yavaş boşaltır, yani **valf kapanma süresi uzar**. Kapanma süresini ölç; daha hızlı kapanma gerekirse MOSFET sınırlarına dikkat ederek **TVS ya da diyot-Zener** koruması düşünülebilir. Bu, fail-safe süresini doğrudan etkileyen ince bir nokta.

**14.3 DS18B20 (3.7 eki).** Öneri: DS18B20'yi al ve yanında bir **su geçirmez 10 kΩ NTC** bulundur (NTC için %1 toleranslı 10 kΩ direnç, analog bölücü 3.3 V ile). DS18B20 için hata yönetimi şart: CRC kontrolü, zaman aşımı, kopuk sensör, fiziksel olarak mantıksız sıcaklık. Sensör okunurken MCU'nun heartbeat ya da valf kontrol döngüsü **bloke olmamalı**.
- **Benim kontrolüm:** `[KOD]` `sketch.ino` sıcaklığı bloke etmeyen bir zamanlayıcıyla (`TEMP_PERIOD_MS`, `TEMP_CONVERSION_MS`) okuyor. CRC ve fiziksel mantıksızlık kontrolünü kodda görmedim, bakmak lazım.

**14.4 Akış hızı ve hücre (5.1 eki, 5.2 eki).**
- Pompa çalışırken akış odanın uzun ekseni boyunca ise ortalama teorik su hızı **≈22 mm/sn**; giriş kanallarında ve file yakınında daha yüksek. Daphnia'nın kendi hareketi ile suyun pasif sürüklemesi birbirinden ayrılmalı.
- Üst camı **kalıcı silikonla yapıştırmak yerine sökülebilir conta** tercih edilmeli: hücreyi temizlemek, hayvanları değiştirmek ve fileyi çıkarmak gerekecek.
- **PETG'nin %100 dolgu ile basılması tek başına su geçirmezliği garanti etmez** (katmanlar arası sızıntı olabilir). Baskıyı önce canlı olmadan suyla test et.
- **Benim kontrolüm:** `[KOD/DOKÜMAN]` `flow-cell/README.md` alt camı yapıştırıp üst camı cepte tutuyor ve "silikon kürlenmesi + 48 saat soak" planlıyor, ama üst camın sökülebilirliği (conta) açık değil. Tasarım kararı gerek.

**14.5 Konumlandırma (5.3 eki).** AquaSentinel'i "içme suyunun güvenli olduğunu kanıtlayan cihaz" olarak değil, **"biyolojik davranış temelli su kalitesi erken uyarı prototipi"** olarak konumlandırmak bilimsel açıdan daha doğru. Ek olarak MCU fail-closed tasarımı değerli ama **endüstriyel güvenlik sertifikalı sistem anlamına gelmez**, bunu belirt. Bu iki cümle Project Hub yazısına girmeli.

**14.6 Kamera kaybı (8.2 eki).** Kamera kaybı tespit edilir edilmez Linux doğrudan `vision_ok=false` göndermeli, MCU'nun heartbeat zaman aşımını beklemesine gerek kalmamalı. Önerilen süreler bir güvenlik standardından değil, test edilmesi gereken tasarım hedefleri. ALARM çıkışı için insan müdahalesi korunmalı.

**14.7 Uzaktan reset (8.3, tam hali) — bizim dashboard özelliğimizi doğrudan ilgilendiriyor.**
- Uzaktan reset, fiziksel buton kadar güvenilir sayılmamalı.
- Dashboard reseti gelince MCU önce şunları kontrol etmeli: kamera sağlığı, taze heartbeat, sensörler, sızıntı durumu, alarm koşulunun bitip bitmediği. Eski ya da tekrarlanan reset komutları kabul edilmemeli.
- **İlk prototipte uzaktan reset valfi doğrudan açmamalı; sistemi READY durumuna almalı. Valfin gerçekten açılması fiziksel butonla olmalı.**
- **Benim kontrolüm:** `[KOD]` Bizde `requestReset()` yalnızca "heartbeat taze mi" diye bakıyor (`safety.h`); dashboard reseti `request_reset` → Bridge → doğrudan NORMAL ve valf açılıyor. Sensör/kamera/alarm-bitti kontrolü yok, READY ara durumu yok. Bu bir tasarım kararı: ChatGPT'nin önerisi güvenli ama dashboard'daki "alarmı sıfırla" butonunun işlevini değiştirir (uzaktan yalnızca onay, açma yerinde). Ayrıca komutların süresi var (10 dk), "tekrarlanan komut" koruması DB tarafında kısmen var (`consumed_at`).

**14.8 MCU çökmesi (8.4, tam hali).**
- Pull-down'lar MCU **reset olurken** MOSFET'i kapalı tutar. Ama **MCU yazılımı kilitlenip GPIO'yu HIGH'da bırakırsa pull-down bunu engelleyemez.** Bunun için **donanımsal watchdog** önemli. İleri sürümde MCU'nun düzenli yenilemesi gereken bağımsız bir **donanım izin devresi** eklenebilir.
- **MOSFET kısa devre olarak arızalanırsa** NC valf enerjili kalabilir. Bu riski azaltmak için **acil durdurma anahtarı MOSFET üzerinden değil, aktüatörlerin fiziksel besleme hattı üzerinden** çalışmalı.
- **Benim kontrolüm:** `[KOD]` `sketch.ino`'da donanımsal (IWDG) watchdog görmedim, yalnızca yazılımsal heartbeat zaman aşımı var `[KOD: bulunamadı]`. Bu gerçek bir boşluk: MCU döngüsü donarsa GPIO son değerinde kalır. Acil durdurmanın besleme hattında olması BOM'da zaten "acil durdurma" olarak önerilen parçayla uyumlu, sadece nereye bağlanacağı belli olmalı.

**14.9 Bütçe ve çek koşulları.** ChatGPT'nin örnek girdisiyle cepten çıkacak tutar **≈4.000 TL** (Robotistan 1.900 + dış alım 4.000 + filament − 2.500 çek, 600 TL çek boşta). Ayrıca öğrenmen gerekenler: çekin **tek siparişte kullanılıp kullanılamadığı**, **KDV'ye uygulanıp uygulanmadığı** ve **kalan bakiyenin korunup korunmadığı**. 2.500 TL senin verdiğin yaklaşık değer, güncel kur ve çek koşulları doğrulanmadı.

---

## 13. Dikkat: ChatGPT'ye ne kadar güvenmeli

- ChatGPT stok ve fiyatları doğrulayamadığını kendisi söylüyor. B ve C gruplarındaki bütçeler **tahmin**.
- Elektrik hesapları (10 W, 3×, 20.000 µF) kendi varsayımlarına bağlı, ölçülmüş değil.
- Arduino dokümanı atıflarını (USB host modu) ben okumadım.
- En sağlam bulgular, kodumuzla doğruladıklarım: **ALARM'da pompanın çalışması**, **darbenin hücre hacminden büyük olması**, **heartbeat'in yalnızca "Linux canlı" demesi**, **zaman aşımlarının uzun olması**.

---

## 15. Uygulananlar ve yapılmayanlar (28 Kasım, kod tarafı)

**Yapıldı** (C++ testleri 784 kontrol, Python testleri 82, hepsi geçiyor; board'a henüz yüklenmedi):
- **ALARM'da pompa durur** (`safety.h`). Pompa yalnızca NORMAL'de çalışır. Valfin girişte olması gerektiği `architecture.md`'ye yazıldı.
- **Zaman aşımları kısaldı:** MCU heartbeat 10 sn → 6 sn, kamera kaybı 30 → 10 sn, az hayvan 60 → 30 sn.
- **Donmuş kamera görüntüsü** artık "kamera kaybı" sayılır (aynı görüntü art arda 10 sn).
- **Pompa darbesinden sonra pencereler atlanır:** MCU'ya `get_pump_quiet_ms` eklendi; darbeden sonra `window + pump_settle_s` dolmadan biten pencereler yargılanmaz. Darbeler arası boşluk 2 × pencere + settle'dan kısaysa uygulama başlamaz. Atlanan pencerelerde "hayvan görünmüyor" izlemesi sürer.
- Uzaktan reset, izleme kaybıyken (kör iken) işlenmez; komut 10 dk bekler.
- Pompa örneği `pump_on_s: 1` olarak düzeltildi (3 sn ≈ 4 mL, hücreden büyük).

**Yapılmadı, nedeni:**
- **Heartbeat'e seq / frame_age yükü:** Linux ana döngüsü donarsa heartbeat zaten durur, donmuş kare Python tarafında yakalanıyor. MCU'ya veri taşımanın ek faydası az, arayüzü değiştirmek de risk. Gerekirse sonra.
- **Donanımsal watchdog (IWDG):** UNO Q'nun Arduino çekirdeğinde sketch'ten erişilebilen bir watchdog API'si olduğunu doğrulayamadım. Doğrulanmamış kodla MCU'yu yeniden başlatma döngüsüne sokma riski var. ArduinoCore-zephyr kaynağına bakılıp board üzerinde denenmeli.
- **Uzaktan reset davranışı (READY ara durumu):** Sahibinin kararını bekliyor.
- **Pompa, valf tam açılana kadar beklemesin gecikmesi:** Mekanik gecikme gerçek parçalarla ölçülmeli.

**Codex incelemesi (salt okunur) bulguları ve karşılığı:**
- Atlanan pencerelerde hayvan izlemesi kopuyor → düzeltildi.
- Quiet süresi yapılandırılmış pencereyle kıyaslanıyordu → gerçek pencere süresiyle kıyaslanıyor, RPC hata verirse (daha önce yanıt vermişse) pencere atlanıyor.
- Reset kör iken işleniyordu → işlenmiyor.
- Frame örneklemesi 8×8 → 4×4 (daha sıkı).
- ALARM/FAILSAFE'e geçişte quiet anında 600000 dönüyor, `millis()` taşmasında faz kayması, heartbeat ile aynı döngüde bloklayan çağrı → kabul edildi, etkisi küçük (ALARM'da dedektör zaten kilitli).
