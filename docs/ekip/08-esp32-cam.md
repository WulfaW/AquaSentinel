# 08 · ESP32-CAM kamera (OV5640)

**Durum:** Ana kamera ESP32-CAM + OV5640 (AI-Thinker pin dizilimi). Wi-Fi üzerinden `http://<IP>:81/stream` adresinde MJPEG yayını çalışıyor. Önceki kamera tablet (DroidCam) yedekte.

**UNO Q üzerinden ölçüm:** VGA (640×480), 6 sn'de yaklaşık 10 FPS. 15 sn'lik denemede bir kez 5 sn kesinti görüldü. Kamera ısındığı için XCLK 10 MHz'e indirildi. Tutucu basılmadı, kamera takılmadı; kalibrasyon ve uzun süreli test bekliyor. [DOLDUR: ölçüm tarihi ve kayıt]

## Gerekenler

- ESP32-CAM OV5640, FTDI programlama kartı ve 150 cm Mini USB-B veri kablosu
- Ayrı 5 V / 2 A adaptör ve dişi jak (12 V hattından beslemeyin)
- Arduino IDE veya `arduino-cli`, ESP32 kart paketi

## 1 · Programı yükleyin

Kendi kodumuzu yazmıyoruz; Espressif'in hazır örneğini kullanıyoruz:

1. Arduino IDE'de ESP32 kart paketini kurun. Kart: **AI Thinker ESP32-CAM**.
2. **Dosya → Örnekler → ESP32 → Camera → CameraWebServer** örneğini açın.
3. `#define CAMERA_MODEL_AI_THINKER` satırının açık, diğer modellerin yorum olduğundan emin olun. Wi-Fi adı ve şifresini kendi ağınıza yazın (şifreyi sohbete ya da repoya yazmayın).
4. FTDI ile bağlayın (GPIO0'ı GND'ye çekip yükleme moduna alın, yükleme bitince çıkarıp reset atın) ve yükleyin.
5. Seri monitörde (115200) çıkan IP'ye tarayıcıdan girin: örnek sayfa açılır.

## 2 · Görüntüyü ayarlayın

Örnek sayfanın sol panelinde:
- **Çözünürlük:** VGA (640×480).
- **Otomatik pozlama (AEC) ve otomatik kazanç (AGC) kapalı**, pozlama ve kazancı elle sabitleyin. Otomatik pozlama hayvan sayımını oynatır.
- **Otomatik beyaz dengesi kapalı.**
- Odak: lensi elle çevirerek 8–12 cm'de netleyin. Lens yapışkanlıysa yavaşça açın. Netleme için hücrenin üstüne bir cetvel veya baskılı desen koyun.

Akış adresi: `http://<IP>:81/stream` (MJPEG).

## 3 · UNO Q'ya bağlayın

Kartın `config.json` dosyasında (Doruk uzaktan değiştirir, ya da ortam değişkeni):

```json
{ "camera_source": "http://<IP>:81/stream" }
```

ya da `AQUASENTINEL_CAMERA=http://<IP>:81/stream`. `vision/live_webcam.py` ile aynı adresi önce laptopta deneyip görüntüyü ve FPS'yi kontrol edin. Kamera sabitlenince `mm_per_px` yeniden kalibre edilir (`vision/calibrate.py`, [#53](https://github.com/WulfaW/AquaSentinel/issues/53)).

### Güç kesilince ayarların geri yüklenmesi

ESP32-CAM güç kesilince ayarlarını unutur. Uygulama her bağlantıda `http://<IP>/status` adresini okur ve yalnızca farklı değerleri gönderir. Aynı saat hızını tekrar göndermek kamerayı kilitleyebilir. Ayarlar okunamazsa uygulama yine de yayını açmayı dener.

`config.json` dosyasında `esp32cam` yoksa uygulama `{"xclk": 10, "framesize": 10, "hmirror": 1}` kullanır. 10 MHz ısınmayı azaltır, `framesize: 10` ESP32 çekirdeği 4.0.0'da VGA'yı seçer, `hmirror: 1` aynalanmış görüntüyü düzeltir. Yalnızca değiştirmek istediğiniz alanları yazın. Otomatik ayarı kapatmak için `"esp32cam": null` yazın.

## 4 · Başarı kriterleri

[#51](https://github.com/WulfaW/AquaSentinel/issues/51): Hücrede netliği, yavru ve yetişkin ayrımını, sabit pozlamayı, bağlantı kopunca FAILSAFE'i ve 48 saatlik yayını kontrol edin. Kamera donarsa uygulama heartbeat'i keser. MCU pompayı durdurma komutu verir. D5 valf çıkışı boş.

## Bilinen belirsizlikler

- Kısa ölçüm uzun yayındaki FPS'i ve kopma sıklığını göstermez.
- Hücre takılınca odağı ve mm/px ölçeğini kontrol edin.
- ESP32-CAM ısınır; 48 saat testinde kopma olursa Wi-Fi kalitesi ve besleme önce kontrol edilir.
