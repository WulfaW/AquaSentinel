# Doğrulanmış ve doğrulanmamış iddialar

**Güncel: 4 Aralık 2026.** Yarışma metinlerine (Project Hub, maker.robotistan, video, jüri sunumu) giren her cümle bu listedeki bir satıra dayanmalı. Bir iddia doğrulama seviyesini geçmeden metne "yapıldı" diye giremez.

## Doğrulama seviyeleri

| Etiket | Anlamı | Ne kanıt sayılır |
|---|---|---|
| **[Y] Yazılım** | Kod ve otomatik testlerle doğrulandı, donanım yok | Test adı + test çıktısı (CI ya da yerel koşu) |
| **[S] Simülasyon** | Sentetik video/veriyle doğrulandı | Test ya da betik + parametreleri; metinde "simülasyonda" diye yazılır |
| **[K] Kartta** | UNO Q üzerinde çalıştı, ama aktüatör/sensör bağlı değildi | Kart kaydı (CSV, log) + tarih |
| **[F] Fiziksel** | Gerçek donanım ve/veya canlı Daphnia ile ölçüldü | Form/fotoğraf/video + tarih + kim yaptı |
| **[—] Doğrulanmadı** | Tasarım, plan ya da varsayım | — |

Bu listede şu an **hiçbir [F] satırı yok.** Parçalar sipariş edilmedi, hücre basılmadı, aktüatörler bağlanmadı.

## 1. Doğrulanmış iddialar

Testler 4 Ara 2026'da yeniden koşuldu: `scripts/test-firmware.sh` → **32 test, 2641 kontrol, 0 hata**; `python -m pytest -q` → **123 geçti**; `npm run test:sql` → **59 kontrol geçti**. 1 Ara kodu (#72 sonrası) karta yüklendi.

### MCU güvenlik kuralları [Y]

Kaynak `app/sketch/safety.h`, testler `app/tests/test_safety.cpp`. Testler kuralların **mantığını** dizüstünde sınar; kartın gerçek pinlerini, MOSFET'i ya da valfi sınamaz.

| İddia | Seviye | Kanıt |
|---|---|---|
| MCU açılışta FAILSAFE'tedir (valf kapalı, pompa durur) | [Y] | `test_safety.cpp`; sketch `setup()` çıkışları `Bridge.begin()`'den önce güvenli yazar |
| 6 sn heartbeat gelmezse FAILSAFE'e geçer | [Y] | `test_safety.cpp` |
| Pompa yalnızca NORMAL'de çalışır (ALARM ve FAILSAFE'te durur) | [Y] | `test_safety.cpp` |
| ALARM kilitlenir; çıkış yalnızca düğme + taze heartbeat ile | [Y] | `test_safety.cpp` |
| Alarm kilidi FAILSAFE boyunca korunur: alarm sırasında Linux donarsa, Linux dönünce kart yeniden ALARM gösterir (tek basışla fark edilmeden silinmez) | [Y] | `alarm_survives_a_linux_freeze` vb. (#69) |
| MCU yeniden başlarsa (kilit RAM'den silinir) `main.py` alarmı tekrar gönderir | [Y] | `test_alarm_is_repeated_after_an_mcu_restart` (#69) |
| Bridge'de reset fonksiyonu **yok**: Linux'tan ya da ağdan valfi açan kod yolu yok | [Y] | `sketch.ino`, `app/README.md` (#69) |
| Sistem kendiliğinden valfi asla açmaz | [Y] | `test_safety.cpp` |
| `millis()` taşması (49,7 gün) kuralları bozmaz | [Y] | `test_safety.cpp` |
| Geçersiz pompa darbe ayarları reddedilir | [Y] | `bad_pump_settings_are_refused` |
| Sketch UNO Q için derlenir | [Y] | CI `scripts/compile-sketches.sh` |

### Linux tarafı ve uzaktan reset [Y]

| İddia | Seviye | Kanıt |
|---|---|---|
| Panelden reset valfi açmaz; kart `REMOTE_RESET` + `REMOTE_RESET_ACK` kaydeder, istek MCU'ya hiç ulaşmaz | [Y] | `app/python/main.py`, `vision/tests/test_app_main.py` |
| Kamera 10 sn görüntü vermezse, görüntü donarsa ya da 30 sn yeterli hayvan görünmezse heartbeat bilerek kesilir | [Y] | `main.py`, `test_app_main.py` (taklit kamera/MCU ile) |
| Pompa durduktan sonra `window_s + pump_settle_s` (10 + 8 = 18 sn) dolmadan biten pencereler yargılanmaz | [Y] | `main.py`, `test_app_main.py` |
| Akış sağlığı: < 5 FPS ya da > 1 sn boşluk içeren pencere yargılanmaz (`STREAM_UNUSABLE`), 30 sn sürerse izleme kaybı; kare zamanı = geliş anı; okuma 5 sn'de zaman aşımı | [Y] | `streamhealth.py`, `streamcam.py`, `test_streamcam.py` (#67, #68); sahte MJPEG sunucusuna karşı, gerçek kamerayla değil ([`camera-stream-tests.md`](../camera-stream-tests.md)). Eşikler geçici |
| İnternet yokken telemetri SQLite tamponunda bekler, tespit ve valf kararı internete bağlı değildir | [Y] | `aquasentinel/telemetry.py`, `test_telemetry.py` |
| Telemetri (ölçüm, olay) yalnızca cihaz sırrıyla `ingest()` üzerinden yazılır; tek başka yazma yolu, giriş yapmış ekip üyesinin `request_reset` RPC'siyle reset **isteği** kaydetmesidir (valfi açmaz) | [Y] | `dashboard/supabase/schema.sql`, `schema.test.mjs` (CI `npm run test:sql`) |
| Depo geçmişinde gerçek bir sır yok; anahtar döndürme gerekmiyor | [Y] | CI `scripts/check-secrets.sh` + Konu 6 denetimi ([`SECURITY-AUDIT.md`](../../dashboard/supabase/SECURITY-AUDIT.md), #62) |
| Sunum modu panelde reset düğmesini hiç göstermez | [Y] | #63 |

### Görüntü işleme ve dedektör [S]

| İddia | Seviye | Kanıt |
|---|---|---|
| Sentetik videoda hız gerçek değerle örtüşür (3,00 → 3,00–3,01 mm/s) | [S] | `vision/tests/test_pipeline.py::test_speed_matches_ground_truth` |
| Hareketsiz hayvanlar da sayılır ve "aktif değil" olarak işaretlenir | [S] | `test_detects_every_animal_including_still_ones`, `test_still_animals_count_as_inactive` |
| Işık kısılınca sahte hayvan oluşmaz | [S] | `test_dimmer_light_does_not_create_false_animals` |
| Sentetik kirletici yalnızca maruziyetten sonra alarm verir | [S] | `test_simulated_pollutant_raises_alarm_only_after_exposure` |

"ALARM 4:31'de" sayısı **simülasyondur** ve metinde öyle etiketli kalmalı; 4 Ara'da yeniden üretildi (`vision/synthetic.py ... --seconds 360 --toxic-at 240`, `vision/replay.py ... --mm-per-px 0.05 --learn 12` → ALARM 270,9 s). "Beş koşuda yanlış alarm yok" ve "günde ~3 yanlış alarm" sayıları taslaklardan çıkarıldı.

**Düzeltme (Konu 2, PR #68, `docs/bilim/algoritma-denetimi.md`):** `anomaly.py` yorumundaki "bağımsız gürültüde yılda birden çok daha az yanlış alarm" iddiası yanlış. Bağımsız pencerelerde beklenen yaklaşık yılda 1–4 alarm ve günde ~2 uyarı; 28 Kasım verisindeki pencere korelasyonuyla (φ ≈ 0,3) günde ~1 alarm. Sentetik çalışma: [`docs/bilim/cusum-calismasi.md`](../bilim/cusum-calismasi.md) [S]. Bu yüzden yazıda **yanlış alarm oranı için hiçbir sayı simülasyondan "bizim sistemin oranı" diye verilmez**; eşikler değişmedi, oran ancak ≥ 48 sa temiz su kaydından ölçülür (D1/D2).

### Kartta çalışma [K]

| İddia | Seviye | Kanıt |
|---|---|---|
| Uygulama UNO Q'da çalışıyor (Linux + MCU sketch yüklü); Aralık başında 1 Ara kodu yüklendi: uygulama açıldı, eşikler 4/7, panele veri gitti, MCU FAILSAFE. Tablete ulaşılamadığı için görüntü işleme bu kodla kartta denenmedi | [K] | `scripts/deploy_board.py` çıktısı ve uygulama kaydı (log depoya eklenmedi) |
| 28 Kas: tablet kamera (DroidCam), renk modu, iki koşu (448 + 195 pencere) kaydedildi | [K] | `data/raw/2026-11-28_board_run{1,2}_*.csv` |
| Kartta ölçülen işleme hızı 9,2–17,5 FPS (960×540, renk modu) | [K] | aynı CSV'ler, `fps` sütunu |
| Kayıt boyunca `mcu_state` hep FAILSAFE kaldı (düğme bağlı değildi, kimse reset yapmadı) | [K] | CSV `mcu_state` sütunu. Bu, "açılışta FAILSAFE, insan olmadan çıkmaz" kuralıyla tutarlı, ama aktüatör bağlı olmadığı için **valfin kapalı kaldığını göstermez** |
| Tablet kapanınca izleme kaybı → heartbeat kesilir → FAILSAFE | [K] | `MEMORY.md` (kullanıcının gözlemi, log eklenmedi) |

## 2. Gözlem var, açıklama doğrulanmadı

| Gözlem | Durum |
|---|---|
| 28 Kas kayıtlarında görünen hayvan sayısı düştü (koşu 1: ilk 10 pencere ort. 30,4 → son 10 pencere 19,1; koşu 2: 17,6 → 9,9) ve dedektör iki koşuda da ALARM'a gitti (`active_fraction down`) | Ölçüm [K]. **Sebep doğrulanmadı.** Konu 2'nin analizine göre koşu 1'in 11:57–12:57 bölümünde hayvan sayısı sabitken hız ve aktif oran düştü (yani yalnızca kadrajdan çıkma açıklamıyor); koşu 2'de sayı ~19'dan ~10'a indi. "Yan ışığa kaçış (phototaxis)" yalnızca olası nedenlerden biridir; ışık, takip kaybı, oksijen, sıcaklık (sensör yoktu, `temp_c` boş), kamera pozlaması, kültürün stresli olması ve kısa öğrenme süresi (o gün `learn_windows`) de olası. Konu 2 inceliyor. Metinde "bir kirlilik tespiti" diye **kullanılmaz**. |
| Koşu 1'de `t_end_s` bir kez sıfırlanıyor | Uygulama koşu sırasında yeniden başlamış olabilir; Konu 2 / Konu 5 bakıyor |

## 3. Doğrulanmamış iddialar (fiziksel test bekliyor)

Her satırın testi [`fiziksel-dogrulama.md`](fiziksel-dogrulama.md) listesindedir.

| İddia | Neden doğrulanmadı | Kim değiştiriyor / ilgili issue |
|---|---|---|
| 1 Ara değişikliklerinin (akış sağlığı, alarm kilidi, reset) kartta davranışı | Kod yüklendi ama kamera akışı ve düğme olmadan sınanmadı | #54, #60 |
| Alarm ve FAILSAFE'te valf gerçekten kapanır, su durur | Valf modeli seçilmedi (#50); valf alınmazsa yalnızca pompa durur | #50, #60, Konu 4 |
| Linux çökerse / uygulama kapanırsa ≤ 6 sn'de pompa durur | Aktüatör bağlı değil | #60, [`mcu-fault-injection-plan.md`](../mcu-fault-injection-plan.md) |
| LR7843 modülleri UNO Q'nun 3,3 V pininden tetiklenir ve tam iletir | Satıcı 3,3–5 V tetikleme diyor; giriş akımı verilmemiş, kartla denenmedi | #11, `hardware/wiring/README.md` kontrol E5 |
| Elektrik kesilince valf kapalı kalır (NC) | Valf yok | #50, #60 |
| MCU açılırken 10 kΩ pull-down'lar MOSFET'leri kapalı tutar | Devre kurulmadı | #11, Konu 4 |
| MCU kilitlenirse sistem güvenli kalır | **Donanım watchdog'u yok** (Konu 1 yeniden araştırdı, 1 Ara: sketch için API yok; saf Zephyr Bridge'i kaldırıyor). Kilitlenme NORMAL'deyken olursa valf açık kalabilir. Önlem: bloklamayan döngü, elle ana şalter, Linux'ta `MCU link error` logu | T10, [`mcu-fault-injection-plan.md`](../mcu-fault-injection-plan.md) |
| Pompa kalkışı kartı resetlemez (1000 µF) | Ölçülmedi | #11, Konu 4 |
| DS18B20 UNO Q'da okunur | Forumda bilinen sorun; denenmedi. **16 Ara: Robotistan'da tükendi, siparişe girmedi** → ilk cihazda sıcaklık sensörü yok, su sıcaklığı kaydedilmiyor ve Q10 telafisi kapalı | #11 |
| Kamera USB-C OTG ile kart VIN'den beslenirken çalışır | Kamera seçilmedi; şu an tablet Wi-Fi | #51, Konu 5 |
| Akış hücresi v2 sızdırmaz, üst cam sökülebilir | Hiç basılmadı. Bağımsız STL denetimi ([`mekanik-denetim.md`](../mekanik-denetim.md), #66): 8 STL kapalı ve tek parça [Y]; `coupon_frame_fit` hatası düzeltildi; **piyasadaki 76 × 26 mm lamlar 75,4 × 25,4 mm cebe girmez** → elinizdeki lamı ölçüp `stl/v2/` ya da `stl/v2/slide_76x26/` seçin; dikenler havada başlıyor (bilinen risk) | #55, #56 |
| Kamera tutucusu 22–155 mm ayarlanır ve rijit | Tasarlandı (`hardware/camera-holder/`, #66), basılmadı | #57 |
| Basılı malzeme (PLA/PETG) ve silikon Daphnia'ya zararsız | 48 sa bekletme testi yapılmadı | #56 |
| Hayvanlar hücrede günlerce sağlıklı kalır | Denenmedi; kültür şu an stresli | #3, #46 |
| `mm_per_px = 0.25` | Tahmin; derinliğe göre ~1,5× değişir | #53 |
| Q10 sıcaklık telafisi | Q10 ölçülmedi, telafi kapalı | #46 |
| Temiz suda yanlış alarm oranı (hedef 0) | Gerçek baseline yok | #46, #52, Konu 2 |
| Gerçek kirleticiyi (NaCl) X dakikada fark eder | Kirletici testi yok | #47 |
| OECD 202 ile karşılaştırma | Yapılmadı, laboratuvar desteği belirsiz | #47 |
| Telegram bildirimi (alarm + fotoğraf) | Bot kurulmadı | #59 |
| Supabase "cihaz sustu" uyarısı (5 dk) | SQL depoda (`offline-alert.sql`), canlı kurulumu bu oturumda doğrulanmadı | Konu 6 |
| Toplam maliyet ≈ X TL | Sipariş yok; Robotistan sepeti ≈ 1.060,21 TL (fiyat [—], ödenmiş değil) | #2 |

## 4. Taslak metinlerde düzeltilecek ifadeler

`docs/project-hub/project-hub-en.md` ve `maker-robotistan-tr.md` **4 Ara'da aşağıdaki tabloya göre düzeltildi**; doğrulanmayanlar `[TODO]` / `[YAPILACAK]` içinde. Tablo, eski ifadeler geri gelmesin diye duruyor.

**20 Ara gözden geçirmesi yapıldı** (takvimdeki 15–21 Aralık maddesi). 16–18 Aralık kararları iki taslağa da işlendi: D4184 → **LR7843**; kamera **ESP32-CAM OV5640** (tablet geliştirme yedeği); **DS18B20 ilk cihazda yok** (tükendi; su sıcaklığı kaydedilmiyor, Q10 telafisi kapalı); arka ışık LED paneli ya da beyaz ekranlı tablet; maliyet satırı tek Robotistan sepeti **≈ 2.540 TL** (16 Ara fiyatları, ödenmedi). "Yapım aşamaları" bölümüne bütünleşik cihazın **CAD görseli** eklendi, altında "basılmadı, monte edilmedi" yazıyor. Test sayıları 20 Ara'da yeniden koşuldu ve değişmedi: **123 pytest**, **59 SQL kontrolü**, **32 MCU testi** (2641 kontrol, test dosyası 4 Ara'dan beri değişmedi). Hâlâ **hiçbir [F] satırı yok**: parça sipariş edilmedi, hiçbir şey basılmadı.

| Taslaktaki ifade | Sorun | Önerilen düzeltme |
|---|---|---|
| "spots stress in seconds" (kısa açıklama) | Gerçek veri yok; simülasyonda 31 sn | Tepki süresi fiziksel testle ölçülene kadar **süre ifadesi hiç kullanılmaz** (ör. "spots stress and closes the water"); ölçülünce gerçek değer |
| "closes the water valve" / "vanayı kapatır" (her yerde) | Valf seçilmedi (#50) | Valf alınırsa kalsın + test kanıtı; alınmazsa "stops the pump and the flow" |
| "sends a Telegram message with a camera image" | Bot kurulmadı (#59) | Kurulup denenince kalsın, yoksa çıkar |
| "We ... tested every material that touches the water for toxicity first" | 48 sa test yapılmadı (#56) | Test yapılınca sonucu yaz |
| "PETG frame" / "PETG filament" | PETG yok, ilk baskılar PLA olabilir (`MEMORY.md`) | Basılan malzemeyi yaz |
| "upper slide sits in a pocket" | v2'de üst cam sökülebilir, contalı + kelepçeli | v2'yi anlat (basılıp denendikten sonra) |
| "The camera plugs straight into the board's USB-C port through an OTG adapter" / "USB kamera" | Şu an tablet (DroidCam MJPEG); ESP32-CAM aday (#51) | Seçilen kamerayı yaz |
| "boş hücreye göre ne kadar koyu olduğundan bulur" (TR) | Kartta `polarity="color"` (renk farkı) çalışıyor | Kalibre edilen modu yaz |
| "26 tests ... 90 Python tests", "26 testle sınanır" | 1 Ara itibarıyla 32 MCU testi (2641 kontrol), 118 Python testi | Yayından önce son sayıyı yaz |
| "panelden de sıfırlama istenebilir" / reset açıklamaları | Doğru ama eksik: artık MCU'da reset fonksiyonu hiç yok ve alarm FAILSAFE'te kilitli kalıyor | Bu iki noktayı ekle |

## Güncelleme kuralı

- Bir fiziksel test yapılınca: satırı 3. bölümden 1. bölüme taşı, seviyeyi [F] yap, form/fotoğraf yolunu ve tarihi yaz.
- Test başarısız olursa satır silinmez: sonuç ve karar yazılır (ör. "valf 0 bar'da açılmadı → alınmadı, güvenlik iddiası pompa durdurmaya indirildi").
- Paralel konular (MCU, CV, mekanik, elektronik, kamera, dashboard) birleştiğinde sayıları ve kanıtları buraya işleyin.
