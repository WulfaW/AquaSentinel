# Kamera akışı: neyin test edildiği, neyin donanım beklediği

Bu belge `app/python/aquasentinel/streamcam.py`, `streamhealth.py` ve `vision/stream_probe.py` içindir.

Yazılım testleri gerçek OpenCV/FFmpeg okuyucusunu
bilgisayardaki sahte bir MJPEG sunucusuna (DroidCam `/video` ve ESP32-CAM `:81/stream` ile aynı
`multipart/x-mixed-replace` biçimi) karşı çalıştırır; yedek tableti, ESP32-CAM'i ve Wi-Fi'yi değil.

**Karttan kısa ölçüm:** Ana kamera ESP32-CAM OV5640, önceki tablet (DroidCam) yedek. VGA 640×480, XCLK 10 MHz. 6 sn'de ≈10 FPS, 15 sn denemede bir kez 5 sn kesinti. Montaj, kalibrasyon ve uzun test bekliyor. Test tarihi ve log: [DOLDUR].


## Ne değişti, neden

| Sorun (eski kod) | Etki | Şimdi |
|---|---|---|
| `cap.read()` ana döngüde, kart ~15 FPS işlerken DroidCam ~30 FPS yolluyor | FFmpeg kuyruğu birikir: her kare çekildiğinden **geç** işlenir, gecikme zamanla artabilir | Arka plan okuyucu akışı boşaltır, yalnızca **en yeni** kare kullanılır |
| Kare zamanı = işlendiği an | Kuyruk/patlama varken hız = yol / yanlış süre | Kare zamanı = **geldiği an** (`frame_time`), `Pipeline` bununla ölçer |
| Akış donarsa `read()` sınırsız bekleyebilir | Ana döngü kilitlenir; heartbeat kendiliğinden durur (MCU yine FAILSAFE olur) ama `MONITOR_LOST` olayı, Telegram uyarısı gitmez | Okuma `read_timeout_s` (5 s) sonra bırakılır (OpenCV ≥ 4.6), ana döngü hiç bloklanmaz |
| Kopunca her `capture()` hemen yeniden bağlanır | Kamera kapalıyken sürekli bağlantı denemesi | 0,5 → 1 → 2 → 4 s bekleyerek yeniden bağlanır |
| Düşük FPS veya kısa kopmalar (< 10 s) içeren pencere de yargılanır | Takipçi boşluk boyunca hayvanları yanlış eşler; hız sudan değil akıştan etkilenir | `StreamHealth`: pencere < 5 FPS veya > 1 s boşluk içeriyorsa **yargılanmaz** (`STREAM_UNUSABLE`); 30 s sürerse izleme kaybı → heartbeat durur → pompa durdurma komutu verilir |

Eşikler (`stream_min_fps` 5, `stream_max_gap_s` 1,0, `stream_bad_timeout_s` 30) **geçicidir**: 28 Kasım
kayıtlarında pencere başına 9,2–17,5 FPS görüldü, eşik bunun altında tutuldu. Kamera seçilince
`stream_probe.py` ölçümüyle güncellenmeli. CUSUM eşiklerine dokunulmadı.

## Fiziksel testler (kamera ve kart ile)

Her test için: tarih, kamera (DroidCam / ESP32-CAM), çözünürlük, Wi-Fi, sonuç ve `app` günlüğü kaydedilsin.

1. **Gerçek FPS ve boşluklar** — `python vision/stream_probe.py <URL> --seconds 600 --csv <kamera>.csv`
   (laptopta) ve aynı adresle kartta. Beklenen: `source_fps`, medyan ve en uzun aralık, `reconnects` = 0.
   DroidCam ile ESP32-CAM'i aynı ışık ve çözünürlükte karşılaştırın (#51).
2. **Gecikme** — `stream_probe.py <URL> --latency gecikme/` ekranda saat gösterir; kamerayı ekrana
   çevirin, kaydedilen dosya adındaki ms ile resimdeki saat farkı = kamera→bilgisayar gecikmesi. 10 kare ortalaması.
3. **Kopma** — uygulama çalışırken yedek tablette DroidCam'i kapatın / ESP32-CAM'in fişini çekin. Beklenen:
   10 s içinde `MONITOR_LOST: no camera image`, en geç 6 s sonra MCU `FAILSAFE`, pompa çıkışı kapalı. Kamerayı
   geri açın: kendiliğinden yeniden bağlanır, `MONITOR_OK`, **pompa çıkışı düğmeye basılana kadar kapalı**.
4. **Donma** — DroidCam'de görüntüyü duraklatın (akışın aynı kareyi mi yolladığı yoksa durduğu mu bilinmiyor).
   Beklenen: `camera image frozen` veya `no camera image` → her iki durumda da pompa durdurma komutu verilir.
5. **Takılan bağlantı** — Wi-Fi'yi kapatın ama tableti ağdan çıkarmayın (bağlantı açık, veri yok).
   Beklenen: ≤ 5 s'de okuma zaman aşımı, sonra yeniden bağlanma denemeleri; ana döngü durmaz (heartbeat
   günlükte 2 s'de bir sürer, sonra blind timeout ile kesilir). Kartın OpenCV sürümünü yazın
   (`python -c "import cv2; print(cv2.__version__)"`); 4.6'dan eskiyse zaman aşımı yoktur.
6. **Zayıf Wi-Fi** — kamerayı routerdan uzaklaştırıp FPS'yi düşürün. Beklenen: FPS < 5 veya > 1 s boşluk
   olan pencereler `STREAM_UNUSABLE`, metrics.csv'ye yazılmaz; 30 s sürerse `camera stream unusable` → pompa durdurma komutu verilir.
7. **Uzun süre** — 48 saat testinde `stream_probe` CSV'si veya app günlüğünden kopma sayısı ve en uzun boşluk.
8. **İşlemci yükü** — okuyucu her kareyi çözer (işlenmeyenleri de). Kartta `top` ile CPU'yu eski sürümle
   karşılaştırın; işlenen FPS (metrics.csv `fps`) düşmemeli.

## Donanımsız doğrulanamayanlar

- ESP32-CAM'in uzun koşudaki FPS'i, gecikmesi, Wi-Fi kopma davranışı ve 48 saat kararlılığı.
- Kartın App Lab imajındaki OpenCV'nin `CAP_PROP_READ_TIMEOUT_MSEC` desteği (yoksa takılan bağlantı
  ancak TCP düşünce biter; izleme zaman aşımında pompa çıkışı kapanır).
- DroidCam'in tek istemci sınırı yüzünden yeniden bağlanmada eski bağlantının ne zaman bırakıldığı.
- ESP32-CAM'in (CameraWebServer) akış biçiminin FFmpeg ile sorunsuz okunması — biçim aynı, ama cihazda denenmedi.
- Kamera→kart gecikmesinin hız ölçümüne etkisi: sabit gecikme hızı değiştirmez, değişken gecikme (jitter) değiştirir; jitter ölçülmeden büyüklüğü bilinemez.
