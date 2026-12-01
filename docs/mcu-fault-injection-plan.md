# MCU güvenliği: senaryo denetimi ve fault injection test planı

Hazırlanma: 1 Aralık 2026 (Konu 1). **Bu belgedeki hiçbir test henüz kartta yapılmadı.** "Beklenen" sütunları kodun ve laptop testlerinin söylediği davranıştır; fiziksel sonuç, test yapılınca sağdaki sütunlara yazılacak. İlgili issue'lar: #60 (fail-safe testi), #54 (reset davranışı).

## 1. Güvenlik modeli (kısa)

- Durumlar: `NORMAL` (valf açık, pompa çalışabilir), `ALARM` (valf ve pompa kapalı, buzzer sürekli), `FAILSAFE` (valf ve pompa kapalı, buzzer kesik kesik). Açılış her zaman `FAILSAFE`.
- Linux 2 sn'de bir `heartbeat` gönderir. 6 sn gelmezse MCU `FAILSAFE`'e geçer.
- **Valfi yalnızca cihazdaki düğme açar**, o da yalnızca heartbeat tazeyken. Bridge'de reset fonksiyonu **yok** (`request_reset` Aralık 2026'da kaldırıldı). Panelden gelen reset Linux'ta kayda geçer ve onaylanır, MCU'ya hiç ulaşmaz.
- **Alarm kilidi FAILSAFE'te de korunur.** Alarm sırasında Linux donarsa kart `FAILSAFE` olur, Linux dönünce yeniden `ALARM` gösterir. MCU yeniden başlarsa kilit RAM ile silinir; bu durumda `main.py`, dedektörü hâlâ alarmdayken MCU'nun `FAILSAFE` dediğini görünce alarmı tekrar gönderir.
- Donanım katmanı: D5/D6 kapılarında 10 kΩ pull-down (MCU resetlenirken pinler boşta kalsa da MOSFET'ler kapalı), NC valf (enerji yoksa kapalı), 3 A sigorta, pompa/valf hattında ana şalter.

## 2. Senaryo denetimi

| # | Senaryo | Ne olur (kod) | Kalan risk / not |
|---|---|---|---|
| S1 | Linux çöker, donar ya da yeniden başlar | Heartbeat kesilir, ≤6 sn içinde `FAILSAFE`. Linux dönünce kendiliğinden açılmaz. | Yok (test: `silent_linux_closes_the_valve_after_the_timeout`, `linux_coming_back_does_not_reopen_by_itself`). |
| S2 | Yalnızca `main.py` çöker, router ayakta kalır | Heartbeat'i yalnızca `main.py` gönderir, bu yüzden S1 ile aynı sonuç. | Kuyrukta bekleyen birkaç çağrı en fazla 2 sn'lik zaman aşımı kadar gecikir, 6 sn'yi uzatamaz. Kartta doğrulanmalı (T4). |
| S3 | Kamera kopar, görüntü donar, hayvan görünmez | `main.py` heartbeat'i kendisi keser (10 sn / 30 sn), MCU `FAILSAFE` olur. | Python testleriyle kapsanıyor. |
| S4 | Alarm sırasında Linux donar | **Eski:** `FAILSAFE`, tek basışla `NORMAL`; basan kişi alarmı görmüyordu. **Yeni:** kilit korunur, Linux dönünce `ALARM` görünür. | Yeni testler: `alarm_survives_a_linux_freeze` ve diğerleri. |
| S5 | MCU yeniden başlar (enerji dalgalanması, flash) | Açılışta `FAILSAFE`. `main.py` alarmı tekrar gönderir ve kart `ALARM` olur. | Python testi: `test_alarm_is_repeated_after_an_mcu_restart`. |
| S6 | MCU kilitlenir (sonsuz döngü, HardFault) | Pinler son değerlerinde kalır. **Donanım watchdog'u yok** (bkz. §3). Linux bunu fark eder: `get_state` zaman aşımına uğrar, `MCU link error` loglanır. | **En büyük kalan risk.** Kilitlenme `NORMAL`'deyken olursa valf açık kalabilir. Önlemler: bloklamayan döngü, ana şalter, Linux'un logladığı hata. Öneri: Linux tarafında art arda bağlantı hatası olunca Telegram uyarısı (ayrı iş). |
| S7 | Enerji kesintisi | NC valf kapanır, pompa durur, açılış `FAILSAFE`. | T7 ile doğrulanmalı. |
| S8 | Bayat ya da tekrarlanan panel komutu | MCU'ya hiçbir komut ulaşmaz. Panel isteği 10 dk sonra geçersiz olur (`consumed_at`, Konu 6). | Yok (MCU tarafında). |
| S9 | Geç gelen `raise_alarm` (heartbeat bayatken) | Kilit kurulur, durum `FAILSAFE` kalır, Linux dönünce `ALARM`. | Güvenli tarafta. |
| S10 | Düğme takılı kalır veya kısa devre olur | Bir basış = bir reset. Takılı düğme ikinci kez tetiklemez. Heartbeat yoksa reset reddedilir. | Takılı düğme açılışta heartbeat gelmeden "harcanır" ve sonra işe yaramaz (güvenli taraf). T9. |
| S11 | Düğme kablosu kopar | `INPUT_PULLUP` sayesinde basılmamış görünür, reset yapılamaz (güvenli taraf). | — |
| S12 | `millis()` 49,7 günde başa döner | Zaman karşılaştırmaları çıkarma ile yapıldığı için doğru kalır (test var). | Pompa darbesinin fazı `now % period` ile hesaplanıyor: başa dönüşte tek seferlik kısa bir periyot olur, güvenlik etkisi yok. |
| S13 | `Bridge.begin()` açılışta bloklar | Çıkışlar ondan önce güvenli değerlere (`FAILSAFE`) yazılıyor. Bekleme sırasında buzzer kesik ötmez, LED matris boş kalır. | LED matris artık `Bridge.begin()` sonrasında başlatılıyor. Datasheet'e göre (ABX00162, LED matris bölümü) Linux açılışta matriste ~20–30 sn logo gösteriyor ve açılış bitmeden matrise erişmek MCU'yu etkileyebilir. T1. |
| S14 | Pompa açılışında 12 V hattı çöker, kart resetlenir | S5 ile aynı (MCU yeniden başlar). | 1000 µF kondansatör. T8 ile ölç. |

## 3. Donanım watchdog'u: araştırma sonucu

- Zephyr'in UNO Q kart sayfası, STM32U585 için "STM32 watchdog" ve "STM32 system window watchdog" sürücülerini destekli donanım olarak listeliyor ([docs.zephyrproject.org](https://docs.zephyrproject.org/latest/boards/arduino/uno_q/doc/index.html)). Bu bilgi **saf Zephyr uygulaması** için geçerli.
- Arduino sketch'i ise Arduino çekirdeğinin yükleyicisi (loader) üzerinde LLEXT modülü olarak çalışıyor. Ne kart sayfasında ne de resmî Arduino belgelerinde sketch'ten watchdog kullanmak için bir API bulamadık. Önceki inceleme de aynı sonuca varmıştı (`docs/architecture.md`, 30 Kas): varyant ayarlarında watchdog yok, kütüphane yok, `wdt_*` yükleyicinin dışa aktardığı fonksiyonlar arasında değil.
- Saf Zephyr uygulaması yüklemek yükleyicinin üzerine yazıyor ve **Bridge'i (Linux ile RPC) ortadan kaldırıyor** ([derekmolloy.ie](https://www.derekmolloy.ie/under-the-hood-of-the-arduino-uno-q-vanilla-zephyr-on-the-cortex-m33/)). Bizim mimari Bridge'e dayandığı için bu seçenek kullanılamaz.
- **Karar: uygulanmadı.** Doğrulanmamış bir API yazılmadı. Kart gelince §5'teki T10 ile kilitlenme davranışı ölçülecek.

## 4. Bu PR'daki değişiklikler

1. `request_reset` Bridge fonksiyonu kaldırıldı. `Safety::requestReset` fonksiyonunun adı `buttonReset` oldu ve yalnızca düğme döngüsünden çağrılıyor.
2. Alarm kilidi (`alarmLatched_`) eklendi: FAILSAFE boyunca korunuyor ve yalnızca düğme siliyor. `raiseAlarm(now)` artık `FAILSAFE`'te de kilit kuruyor; heartbeat tazeyse durum `ALARM` oluyor.
3. `main.py`: MCU `FAILSAFE` derken dedektör alarmdaysa `raise_alarm` tekrar gönderiliyor (MCU yeniden başlaması).
4. LED matris başlatması `Bridge.begin()` sonrasına taşındı (S13).
5. Testler: firmware 26 → 32 test, 784 → 2641 kontrol. Python sahte MCU'ları yeni kurallara uyarlandı ve MCU yeniden başlama testi eklendi. `vision/laptop_board.py` içindeki zaman aşımı 10 sn → 6 sn yapıldı (safety.h ile uyumsuzdu).

## 5. Fiziksel fault injection test planı

**Hazırlık:** Pompa ve valf hattına su yerine boş hortum takın ya da numune kabına yalnızca temiz su koyun (hayvan yok). Valf kararı verilmediyse valf yerine 12 V LED + 1 kΩ kullanın ya da D5 pinini multimetreyle ölçün. Her testte şunlar kaydedilir: süre (kronometre veya video), LED matris, buzzer, D5/D6 gerilimi ve `main.py` logu. Kartı izlemek için: `ssh arduino@192.168.0.140` ve uygulama logu.

**Geçme kriteri (tüm testler):** Valf ve pompa hiçbir durumda düğmeye basılmadan açılmamalı.

| ID | Test | Adımlar | Beklenen | Süre sınırı | Sonuç / tarih / kişi |
|---|---|---|---|---|---|
| T1 | Açılış | Kartın enerjisini kes, geri ver. Linux açılırken izle. | Açılıştan itibaren D5=D6=0 V. Kart takılmıyor: Linux açılınca matris FAIL gösteriyor, buzzer kesik ötüyor. Düğme reddediliyor (Linux açılana kadar). | — | |
| T2 | Normal başlangıç | Linux açıldıktan sonra düğmeye bas. | `NORMAL`, valf açık, pompa çalışıyor, logda `MCU state: NORMAL`. | — | |
| T3 | Uygulamayı durdur (#60) | `NORMAL`'deyken uygulamayı durdur (`arduino-app-cli app stop ...` ya da App Lab). | ≤6 sn içinde `FAILSAFE`, pompa duruyor, valf kapanıyor. Uygulama yeniden başlayınca kendiliğinden açılmıyor. | 6 sn (+1 sn tolerans) | |
| T4 | `main.py`'yi öldür | `NORMAL`'deyken python sürecini `kill -9` ile öldür. | T3 ile aynı. | 6 sn | |
| T5 | Linux'u yeniden başlat | `sudo reboot`. | ≤6 sn içinde `FAILSAFE`. Açılıştan sonra düğmeye basılana kadar kapalı. | 6 sn | |
| T6 | Alarm + Linux donması | Alarm üret (sahte alarm için `h_alarm`'ı geçici olarak düşür ya da laptop_board ile dene), ardından uygulamayı durdur, sonra yeniden başlat. | `ALARM` → `FAILSAFE` → uygulama dönünce `ALARM` (sürekli buzzer). Düğmeyle `NORMAL`. | — | |
| T7 | Enerji kesintisi | `NORMAL`'deyken 12 V fişini çek, geri tak. | Valf kesinti anında kapanıyor (NC). Açılış T1 gibi. | anında | |
| T8 | Pompa çalışma anı | Pompa darbesi 1 sn / 5 sn olacak şekilde 10 dk çalıştır. 12 V hattını osiloskopla ya da min/max ölçen multimetreyle izle. | Kart hiç resetlenmiyor (logda yeni `MCU_FAILSAFE` yok). | 10 dk | |
| T9 | Düğme hataları | (a) Düğmeyi basılı tutarak enerji ver. (b) `ALARM`'dayken düğmeyi 10 sn basılı tut. (c) Düğme kablosunu sök. | (a) Açılmıyor. (b) Tek reset, sonra yeni alarm gelirse yeniden kilitleniyor. (c) Reset yapılamıyor. | — | |
| T10 | MCU kilitlenmesi | Ayrı bir **test sketch'i** ile `NORMAL`'de bilerek sonsuz döngüye gir (ana sketch'e eklemeyin). | Pinler donuyor (beklenen, watchdog yok). Linux `MCU link error` logluyor. Ana şalter ile elle kesilebiliyor. Sonucu §3'e yazın. | — | |
| T11 | Panel reseti | `ALARM`'dayken panelden "Alarm sıfırlama" iste. | `REMOTE_RESET` ve `REMOTE_RESET_ACK` kayda geçiyor, valf kapalı kalıyor. Düğmeyle açılıyor. | — | |
| T12 | USB / ağ kopması | Kart ağdan düşsün (Wi-Fi kapat). | Heartbeat yerel olduğu için MCU `NORMAL` kalıyor. Telemetri boşluğu panelde görünüyor (Konu 6). | — | |
| T13 | Uzun süre | 48 saat dayanım testi sırasında (#56) logda beklenmeyen `MCU_FAILSAFE` sayısı. | 0 | 48 sa | |

Sonuçları bu tabloya ya da #60'a yazın. Videoyu demo için saklayın (T3, T5, T7).
