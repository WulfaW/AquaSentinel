> **Güncelleme (1 Ara 2026):** Bu metin Kasım'daki incelemeler için yazıldı. Sonradan değişenler: pompa PWM'siz aç/kapa, diyot 1N4007, 12 V → 3 A sigorta → kart VIN (hep açık) + ana şalter → yalnızca pompa/valf hattı. Güncel bağlantı tablosu: [`hardware/wiring/README.md`](../hardware/wiring/README.md). Yeni bir incelemeye göndermeden önce oradan kontrol edin.

> **Arşiv:** Aşağıdaki kamera, valf, fiyat ve teslim varsayımları eski incelemeye aittir. Güncel durum için [proje belleğine](../MEMORY.md) ve [takvime](yarisma/takvim.md) bakın.

Aşağıda bir donanım projesinin özeti var. Sıfırdan, bağımsız bir gözle incelemeni istiyorum: malzeme listesi (BOM), voltaj/akım uyumu, mimari ve kamera seçimi. Sorular en sonda.

# 1) Proje: AquaSentinel

Daphnia magna (su piresi) davranışından suyun toksisitesini canlı izleyen bir erken uyarı sistemi. Su kirlenince hayvanların yüzme hızı ve aktif oranı normalden sapar. Sistem kamerayla hayvanları izler, normal davranışı temiz suda öğrenir, sapma sürerse ALARM verir ve normalde kapalı bir valfle su akışını keser. Arduino UNO Q yarışması (Robotistan, Project Hub) için yapılıyor. Geliştirme bitişi ve yayın: 30 Aralık 2026. Hayvanlar canlı olduğu için biyoloji kritik yolda.

Not: Hayvan türünün D. magna olduğu henüz doğrulanmadı (D. pulex olabilir). Kamera görüntüsünde hayvanlar turuncu-kahverengi, birkaç piksellik lekeler.

## Arduino UNO Q'nun rolü (iki işlemcili kart, 4 GB, ABX00173)
- Linux tarafı (Qualcomm QRB2210, Debian): Python uygulaması. Kameradan görüntü alır, OpenCV ile hayvanları bulur, takip eder, metrik çıkarır, anomali kararını verir (CUSUM), Supabase'e telemetri yollar (çevrimdışıyken SQLite'ta biriktirir), Telegram uyarısı.
- MCU (STM32U585, Arduino sketch): su güvenliğinden sorumlu. Pompa, valf, buzzer, buton, sıcaklık sensörü, LED matrisi. Linux çökse bile valf güvenli durumda kalır.
- Kural: suyu güvende tutan her şey MCU'da, hesap/ağ gerektiren her şey Linux'ta.
- İki taraf dahili UART üzerinden "Bridge" ile konuşur (256 bayt mesaj sınırı): heartbeat, durum, kısa değerler.

## MCU durum makinesi
- Açılışta FAILSAFE. Linux'tan her ~2 sn heartbeat beklenir, 10 sn gelmezse FAILSAFE.
- NORMAL: valf açık, pompa çalışır. ALARM: valf kapalı, pompa çalışır (örneklemeye devam), buzzer + LED. FAILSAFE: valf kapalı, pompa durur, buzzer aralıklı, LED "FAIL" yavaş yanıp söner.
- ALARM/FAILSAFE'ten çıkmak her zaman insan gerektirir (fiziksel buton D4 veya dashboard'dan uzaktan reset) ve taze heartbeat ister. Sistem suyu kendiliğinden asla yeniden açmaz.
- Pompa darbe modunda çalışır (tam debi ~80 ml/dk hayvanlar için çok güçlü): örn. 60 sn'de 3 sn.

# 2) Kodun beklediği fiziksel bileşenler ve pinler

Tüm GPIO'lar 3.3 V mantık, pin başına en fazla 20 mA. D0/D1 (UART) kullanılmıyor.

| UNO Q pini | Bağlantı | Not |
|---|---|---|
| VIN | 12 V DC jack (+) | Kart girişi 7–24 V (kart üstünde buck) |
| GND | Ortak toprak | |
| 5V | Buzzer (+) | Kartın 5 V rayı |
| 3.3V | DS18B20 VDD + 4.7 kΩ pull-up | |
| D2 | DS18B20 veri (OneWire) | UNO Q'da OneWire zamanlama riski var (Zephyr). Yedek: 10 kΩ NTC + analog pin |
| D4 | Reset butonu → GND | İç pull-up, basılı = LOW |
| D5 | MOSFET modülü #1 sinyal (valf), 10 kΩ → GND | HIGH = valf açık |
| D6 | MOSFET modülü #2 sinyal (pompa), 10 kΩ → GND | HIGH = pompa açık (PWM yok, zamanlı aç/kapa darbeleri) |
| D7 | 1 kΩ → BC337 NPN taban (buzzer sürücü) | HIGH = buzzer açık |

Parçalar ve beslemeler:
- 12 V 3 A adaptör (5.5×2.1 mm, artı uç içte) tek ana besleme. Kart VIN'den, pompa ve valf MOSFET modülleri üzerinden aynı 12 V'tan.
- Peristaltik pompa: Kamoer NKP-DC-S10, 12 V, 5 W (~0.42 A), ≥80 ml/dk, 3/5 mm silikon hortum. D4184 MOSFET modülüyle low-side anahtarlanır; PWM ve yumuşak kalkış yok, tam aç/kapa (ör. 1–3 sn / 60 sn darbe), flyback 1N4007 + 100 nF.
- Solenoid valf: 12 V DC, normalde KAPALI, doğrudan etkili (0 bar minimum basınç), gıda sınıfı plastik gövde, <0.5 A. (Robotistan'ın valfleri pilot kumandalı, yerçekimi akışında açmıyor.) D4184 modülüyle anahtarlanır.
- Her yük için 1N4007 flyback diyot (şerit katot → yük +).
- D4184 modülleri: giriş 2.5–20 V, 3.3 V mantık uyumlu, 36 V / 10 A yük. 10 kΩ pull-down'lar MCU açılırken pinler yüzerken MOSFET'leri kapalı tutar (fail-closed).
- 1000 µF 25 V kondansatör 12 V rayında (pompa kalkışındaki gerilim düşüşü kartı resetlemesin diye).
- Buzzer: 12 mm aktif buzzer, 4–8 V, ≤30 mA, 5 V'tan BC337 ile sürülür.
- Sıcaklık: su geçirmez DS18B20 (3.0–5.5 V).
- Işık: A5 USB LED tracing pad (arkadan aydınlatma). Kendi USB şarjında, 12 V hattında DEĞİL (pompa başlayınca titremesin). Görüntü işleme sabit aydınlatma varsayar.
- 12 V kablolaması breadboard'dan geçmez (vidalı klemens + ≥0.5 mm² kablo), breadboard yalnızca 3.3 V/5 V sinyal taşır.
- Kamera: şu an USB kamera beklentisi var (karta USB-C OTG ile). Kartın tek USB-C portu var. USB-C portunun kart VIN'den beslenirken host modunda kameraya 5 V verip vermediği DOĞRULANMADI (ilk günde test edilecek). Yedek plan: PD girişli, harici beslemeli USB-C hub + 27 W USB-C adaptör.
- Yazılım kamerayı ayrıca bir akış URL'si (http MJPEG/rtsp) olarak da kabul ediyor. Şu an telefon/tablet + DroidCam ile çalışıyor (DroidCam yalnızca tek istemciye izin veriyor).

# 3) Flow cell (akış hücresi), sıvı döngüsü, görüntü işleme kısıtları

Mekanik: 3D baskı PETG çerçeve (≈81.4 × 31.4 × 5.1 mm, ≈10 g), iki standart cam lam (75×25×1–1.2 mm) ile kapatılıyor. Görüntüleme odası 40 × 15 × 4 mm (su hacmi ≈3 ml, plenumlarla). Alt cam düz yapıştırılıyor, üst cam cepte. Giriş/çıkışta hortum dikenleri (3.0 mm gövde, 3 mm iç çaplı silikon için). İki ~200 µm naylon/paslanmaz file şeridi hayvanların hücrede kalmasını sağlıyor. Giriş ve çıkış yüksekliği 2.0/2.6 mm (kabarcıkları taşısın diye çıkış yüksek). Derinlik 3.5 / 4 / 5 mm varyantları var; 4 mm ilk baskı. Destek yok, %100 dolgu, 0.2 mm katman.

Sıvı döngüsü: numune suyu → peristaltik pompa → hücre girişi → plenum → file → görüntüleme odası → ikinci file → çıkış → normalde kapalı valf. ALARM'da valf kapanır ve hücreye daha fazla kirli su girmez. Pompa darbeli çalışır.

Görüntü işleme (OpenCV):
- Hayvanlar parlak arka ışıkta koyu siluet (bright-field) varsayımıyla tasarlandı. Mevcut kamerada arka ışık yok ve hayvanlar turuncu-kahverengi, kap gri-mavi, bu yüzden renk modu (kırmızı − mavi, yerel ortalamaya göre) eklendi ve kartta çalışıyor (~13 FPS, 960×540). Gri/koyuluk modu kenar çizgilerini, ızgarayı ve DroidCam yazısını hayvan sanıp %72 yanlış ALARM üretiyordu.
- Takip: en yakın komşu eşleştirmesi, zaman damgasıyla hız (mm/sn), pencere (≈10 sn) başına medyan hız ve aktif hayvan oranı; alarm kararı kendi temiz su baseline'ına göre CUSUM (uyarı eşiği 4, alarm eşiği 7).
- Kısıtlar: sabit pozlama ve sabit odak gerekli. Kameranın hücreyi ~5–10 cm mesafeden net görmesi gerekiyor. Otomatik odak ve geniş açı istenmiyor. Piksel→mm kalibrasyonu cetvel/kareli kâğıtla yapılıyor (şu an mm_per_px=0.25 tahmini). Kamera suya 7 cm yakınken derinlik 5 cm'de ölçek yaklaşık 1.5× değişiyor (yüzeye yakın hayvan daha büyük ve hızlı görünür). Hız sıcaklıkla çok değiştiği için sıcaklık sensörü var. Küçük hayvanlar (yavrular) kullanılmayacak, büyükler kullanılacak. Düşük FPS hızı hafif düşük ölçer.
- Güvenli tarafta kalma: kameradan 30 sn görüntü gelmezse ya da 60 sn çok az hayvan görünürse heartbeat durur ve MCU valfi kapatır.

# 4) Bütçe ve kamera ikilemi

Bütçe: Robotistan'dan kullanılacak 50 USD hediye çeki (yaklaşık 2.500 TL, koşulları kontrol edilecek) + Robotistan'ın satmadığı parçalar için dışarıdan ek alım. Kural: Robotistan satıyorsa parça oradan alınmalı. 1.500 TL üzeri siparişte ücretsiz kargo var.

Robotistan'dan alınacaklar (fiyatlar 27 Kasım, TL): pompa 426,52; 2× D4184 modül 103,70; 1N4007 paketi 0,93; DC jack 9,88; DS18B20 69,13; direnç paketleri (4.7K/1K/10K) 0,75; buzzer 12,35; 16 mm buton 11,11; BC337 4,32; 1000 µF kondansatör 9,26; breadboard 57,71; jumper kablo seti 56,17. Alt toplam ≈762 TL. PETG filament 744 TL (ekipte varsa alınmayacak).

Robotistan'ın satmadığı / uymayan parçalar: 12 V normalde kapalı doğrudan etkili solenoid valf; 12 V 3 A adaptör (Robotistan'da stok yok, 2 A yetmiyor); UVC USB mikroskop kamera (Robotistan'da stokta yok ya da ≥5.000 TL); A5 LED tracing pad; 3 mm iç çaplı gıda sınıfı silikon hortum ve 3 mm dikenli bağlantılar; akvaryum silikonu (küf önleyicisiz); ~200 µm file; lam camları; M3 vidalar; USB-C OTG adaptör.

Kamera ikilemi:
- Seçenek A: ESP32-CAM + OV5640 (Robotistan ürün kodu 25288), KDV dahil 1.012,03 TL (843,36 + KDV), ayrıca FTDI programlama kartı 99,41 TL. Wi-Fi MJPEG akışı verir (yazılımımız URL kabul ediyor). Çekinceler: USB yok (programlayıcı gerekli), sayfada otomatik odak mı sabit odak mı belli değil, yakın odak için lensin elle ayarlanması gerekebilir, Wi-Fi kopması/ısınma/güç dalgalanması, ESP32 tarafına kamera sunucusu yazma işi, kamera kaybında sistemin valfi kapatması (yanlış alarm riski).
- Seçenek B: UVC USB mikroskop kamera (manuel odak, ≥1080p, tercihen Type-C). Karta doğrudan takılır, Wi-Fi'ye bağımlı değil. Ama Robotistan'da yok, dışarıdan fiyatı yüksek, USB-C portun host modunda VIN'den beslenirken güç verip vermediği doğrulanmadı.

Zaman çok kısıtlı: hiçbir donanım parçası henüz sipariş edilmedi.

# 5) ChatGPT'ye sorular

Yukarıdakileri sıfırdan, bağımsız olarak değerlendir ve şunları yap:
1. Eksik parçaları belirle (güvenlik, güç, bağlantı, mekanik, sızdırmazlık, su içinde elektrik güvenliği dahil).
2. Gereksiz ya da fazla pahalı parçaları belirle. Daha ucuz/basit eşdeğer var mı?
3. Voltaj/akım uyumsuzluklarını kontrol et: 12 V 3 A bütçesi, MOSFET modülleri (D4184, 3.3 V mantık), flyback diyotlar, buzzer sürücüsü, pompa kalkış akımı ve 1000 µF kondansatörün yeterliliği, UNO Q'nun VIN ve USB-C host güç davranışı, DS18B20/OneWire riski.
4. Kamera + aydınlatma için en mantıklı seçimi öner: ESP32-CAM OV5640 mu, UVC USB mikroskop mu, başka bir seçenek mi (Raspberry Pi kamera, USB webcam + makro lens vb.)? Hücreyi (40×15×4 mm) 5–10 cm'den net görme, sabit odak, düşük gecikme, Wi-Fi güvenilirliği ve alarm sisteminde fail-closed davranış açısından karşılaştır.
5. Yukarıdaki kısıtlarla (≈2.500 TL Robotistan çeki + dışarıdan ek parçalar, 30 Aralık son tarih) sıfırdan en mantıklı nihai malzeme listesini çıkar: Robotistan'dan alınacaklar, dışarıdan alınacaklar, tahmini toplam maliyet ve sipariş sırası.
6. Mimaride (MCU güvenlik, Linux hesap ayrımı, heartbeat, fail-closed açılış, darbeli pompa, tek ortak toprak, birden fazla besleme) teknik hata ya da risk görürsen belirt ve düzeltme öner.
7. Ürün sayfalarını ya da mevcut stoğu kontrol edemiyorsan hangi bilgilere dayandığını ve neyi doğrulamam gerektiğini açıkça yaz. Emin olmadığın şeyleri tahminle doldurma.
