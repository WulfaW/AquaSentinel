# 08 · ESP32-CAM kamera (yedek, satın alma onayı bekliyor)

**Durum:** Robotistan'ın cevabı ve çek koşulları gelmeden sipariş verilmedi ([#51](https://github.com/WulfaW/AquaSentinel/issues/51)). Bu rehber kamera gelirse ne yapılacağını anlatır. Tablet (DroidCam) bu sırada çalışmaya devam eder.

**Neden:** Kamera hücreye sabitlenir, tablete bağlı kalmayız, DroidCam'in "tek istemci" sınırı kalkar. Uygulama zaten ağ akışı okuyabiliyor (`camera_source`, `streamcam.py`), yeni kod gerekmez.

## Gerekenler

- ESP32-CAM OV5640 (ürün kodu 25288) ve FTDI programlama kartı (3,3/5 V seçilebilir)
- Evdeki 5 V / 2 A USB şarj adaptörü ve kablo (kameranın beslemesi; 12 V hattından beslemeyin)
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
- **Çözünürlük:** uygulama varsayılan olarak VGA (640×480) kullanır. FPS çözünürlük, JPEG kalitesi ve Wi-Fi'ye bağlı; ölçmeden değer vermeyin.
- **Otomatik pozlama (AEC) ve otomatik kazanç (AGC) kapalı**, pozlama ve kazancı elle sabitleyin. Otomatik pozlama hayvan sayımını oynatır.
- **Otomatik beyaz dengesi kapalı.**
- Odak: lensi elle çevirerek 8–12 cm'de netleyin. Lens yapışkanlıysa yavaşça açın. Netleme için hücrenin üstüne bir cetvel veya baskılı desen koyun.

Akış adresi: `http://<IP>:81/stream` (MJPEG).

## 3 · UNO Q'ya bağlayın

Kartın `config.json` dosyasında (Doruk uzaktan değiştirir, ya da ortam değişkeni):

```json
{ "camera_source": "http://<IP>:81/stream" }
```

ya da `AQUASENTINEL_CAMERA=http://<IP>:81/stream`. `vision/live_webcam.py` ile aynı adresi önce laptopta deneyip görüntüyü ve FPS'yi kontrol edin. Kamera 8–12 cm yükseklikte olduğundan `mm_per_px` yeniden kalibre edilir (`vision/calibrate.py`, [#53](https://github.com/WulfaW/AquaSentinel/issues/53)).

### Güç kesilince ayarların geri yüklenmesi

ESP32-CAM güç kesilince ayarlarını unutur. Uygulama her bağlantıda `http://<IP>/status` adresini okur ve yalnızca farklı değerleri gönderir. Aynı saat hızını tekrar göndermek kamerayı kilitleyebilir. Ayarlar okunamazsa uygulama yine de yayını açmayı dener.

`config.json` dosyasında `esp32cam` yoksa uygulama `{"xclk": 10, "framesize": 10, "hmirror": 1}` kullanır. 10 MHz ısınmayı azaltır, `framesize: 10` ESP32 çekirdeği 4.0.0'da VGA'yı seçer, `hmirror: 1` aynalanmış görüntüyü düzeltir. Yalnızca değiştirmek istediğiniz alanları yazın. Otomatik ayarı kapatmak için `"esp32cam": null` yazın.

## 4 · Başarı kriterleri

[#51](https://github.com/WulfaW/AquaSentinel/issues/51)'deki listeyle aynı: net görüntü, yavru ve yetişkin ayrımı, gerçek FPS, sabit pozlama, MJPEG bağlantısı, kopunca FAILSAFE, 48 saat kesintisiz yayın, tablet ile hız karşılaştırması. Kamera donarsa (aynı kare tekrar ederse) uygulama zaten izlemeyi kaybedilmiş sayar ve valfi kapatır.

## Bilinen belirsizlikler

- 720p'de Wi-Fi FPS'i kesin değil; 5 MP görüntü almak yayın çözünürlüğü demek değil, kırpınca Daphnia başına piksel azalır.
- OV5640'ın otomatik odak donanımı bu kartta varsa ayarlamak için ek bir firmware gerekir; Robotistan'a sorulacak.
- ESP32-CAM ısınır; 48 saat testinde kopma olursa Wi-Fi kalitesi ve besleme önce kontrol edilir.
