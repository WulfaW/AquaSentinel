# Risk matrisi ve arıza senaryoları

**Güncel: 1 Aralık 2026.** İki bölüm var: (A) projenin 30 Aralık'a yetişme riskleri, (B) cihazın çalışırken karşılaşabileceği arızalar ve sistemin verdiği yanıt. B bölümündeki "Beklenen yanıt" sütunu **koddan ve testlerden** gelir; "Fiziksel kanıt" sütunu boş olanlar donanımda denenmedi ([`fiziksel-dogrulama.md`](fiziksel-dogrulama.md)).

Puanlama: Olasılık (O) ve Etki (E) 1–5; Skor = O × E. **≥ 15 kırmızı**, 8–14 sarı, ≤ 7 yeşil. Puanlar ekip tahminidir, ölçüm değildir.

## A · Proje riskleri

| # | Risk | O | E | Skor | Önlem | Tetikleyici / karar tarihi | Sahip |
|---|---|---|---|---|---|---|---|
| P1 | **Sipariş gecikir** (çek kayıp, kargo) → montaj, baseline ve video kayar | 4 | 5 | **20** | Çek için Robotistan'a hemen yaz; bulunamazsa kritik parçaları (pompa, MOSFET, sigorta, DS18B20) çeksiz al, kamera kitini erteleme | Sipariş **5 Ara**'ya kadar verilmediyse planı "asgari demo"ya indir (bkz. [`takvim.md`](takvim.md)) | WulfaW |
| P2 | **Daphnia kültürü çöker** (1 Ara: koku, dipte ölüler) | 4 | 5 | **20** | Beslemeyi azalt, su değişimi, ölüleri al, ikinci kültür kabı; gerekirse yeni kültür | Kültür 8 Ara'ya kadar toparlanmazsa yeni kültür | Kerem |
| P3 | Hücre v2 sızdırır / baskı başarısız / **lam cebe girmez** (76 × 26 lam, 75,4 × 25,4 cep) | 3 | 4 | 12 | Önce lamı kumpasla ölç, doğru STL setini seç (`stl/v2/` ya da `slide_76x26/`); 4 numune; alternatifler [`mekanik-denetim.md`](../mekanik-denetim.md) | M0, M1 sonucu | Kerem |
| P4 | Valf uygun değil ya da alınmaz | 3 | 3 | 9 | Pompa durdurma tek kapama olur; güvenlik iddiası daraltılır ([`iddialar.md`](iddialar.md)) | #50, 3 Ara | WulfaW |
| P5 | Kamera kararı gecikir / ESP32-CAM odak tutmaz | 3 | 3 | 9 | Tabletle devam (çalışıyor [K]) | #51, 5 Ara | WulfaW |
| P6 | Temiz su baseline'ında yanlış alarm çok (sentetik çalışma: 28 Kas'taki pencere korelasyonuyla bugünkü eşiklerde **günde ~1 alarm** beklenir, [`cusum-calismasi.md`](../bilim/cusum-calismasi.md)) | 4 | 4 | **16** | Önce ışık/sıcaklık düzeni; eşikleri **yalnızca** baseline verisiyle ve ayrı veriyle doğrulayarak ayarla | D2 sonucu | WulfaW, Konu 2 |
| P7 | Kirletici testi için laboratuvar desteği yok | 3 | 3 | 9 | Hiçbir kirletici maruziyeti, sorumlu bir öğretmen/laboratuvar sorumlusunun onayı ve atık kuralları (rehber 07) olmadan yapılmaz. Onay yoksa kirletici koşuları yapılmaz ve OECD 202 kısmı "yapılamadı" diye dürüstçe yazılır | 8 Ara | WulfaW |
| P8 | Yanlış/abartılı iddia yayında kalır (jüri güveni) | 3 | 4 | 12 | [`iddialar.md`](iddialar.md) §4 tablosu, yayın öncesi kapı | 21 Ara gözden geçirme | WulfaW |
| P9 | Depoda gizli anahtar sızıntısı (repo public olacak) | 2 | 5 | 10 | CI `check-secrets.sh`, Konu 6 denetimi, `.env` git-ignored | Yayından önce son tarama | WulfaW |
| P10 | Demo videosu son güne kalır | 3 | 4 | 12 | Kartsız prova (rehber 05), parçalar gelince hemen kısa çekimler | 22 Ara | WulfaW |
| P11 | Paralel PR'lar (Konu 1–7) çakışır / birleşmeden kalır | 3 | 2 | 6 | Her konu kendi dosyası; MEMORY/README/mimari yalnız Konu 7'de; birleştirme sırası takvimde | 5 Ara | WulfaW |
| P13 | D4184 modülleri 3,3 V kapıda tam açılmaz (veri sayfası garanti etmiyor) → MOSFET ısınır, pompa zayıf | 2 | 3 | 6 | Kontrol E5 (OUT+/OUT− ≥ 11 V); olmazsa NPN seviye çevirici ya da mantık seviyeli modül, kod değişmez | #11 kablolama günü | WulfaW |
| P14 | 1 Ara birleşmeleri karta yüklenmeden fiziksel testler yapılır (eski davranış ölçülür) | 3 | 3 | 9 | Fiziksel testlerden önce `deploy_board.py`, commit'i forma yaz | Kablolamadan önce | WulfaW |
| P12 | Dorukhan'ın rolü belirsiz → iş yükü iki kişide | 4 | 2 | 8 | Analiz (rehber 06/07) ya da demo videosu önerilebilir | 5 Ara | WulfaW |

## B · Arıza senaryoları (FMEA, kısa)

Ayrıntılı arıza enjeksiyonu adımları ve senaryo denetimi: [`docs/mcu-fault-injection-plan.md`](../mcu-fault-injection-plan.md) (Konu 1, #69). Aşağıdaki tablo jüri ve yazı için özettir.

| # | Arıza | Algılama | Beklenen yanıt | Kaynak (kod/test) | Kalan risk | Fiziksel kanıt |
|---|---|---|---|---|---|---|
| F1 | Linux uygulaması çöker / donar | Heartbeat 6 sn gelmez | MCU → FAILSAFE: valf kapalı, pompa durur, FAIL + buzzer | `safety.h` `tick()`, `test_safety.cpp` | — | G6 [ ] |
| F2 | Linux yeniden başlar | Heartbeat kesilir; açılışta da düğme bekler | FAILSAFE, insan reseti gerekir; alarm varsa kilit korunur ve Linux dönünce ALARM görünür | aynı, `alarm_survives_a_linux_freeze` | — | G7 [ ] |
| F2b | MCU yeniden başlar (enerji dalgalanması, yükleme) | Açılış FAILSAFE | Kilit silinir; `main.py` dedektör hâlâ alarmdaysa alarmı tekrar gönderir | `test_alarm_is_repeated_after_an_mcu_restart` | — | G7b [ ] |
| F3 | 12 V elektrik kesintisi | — | NC valf yay ile kapanır, pompa durur; dönüşte MCU FAILSAFE'te açılır | `safety.h` başlangıç durumu; valfin NC olması | Valf seçilmedi (#50); bulut 5 dk sonra "cihaz sustu" (canlı kurulum doğrulanmadı) | G8 [ ] |
| F4 | **MCU kilitlenir** (yazılım hatası) | MCU tarafında yok: **donanım watchdog'u yok**; Linux `get_state` zaman aşımında `MCU link error` loglar | Çıkışlar son durumda kalabilir (NORMAL'deyse valf açık). Önlem: döngü bloklamaz, çıkışlar her döngüde yazılır; elle **ana şalter** | `docs/architecture.md`, fault injection planı S6 | **Kırmızı kalan risk.** Konu 1 (1 Ara) sketch için watchdog API'si bulamadı; yarışma metninde açıkça yazılmalı. Öneri: art arda `MCU link error` → Telegram uyarısı (yapılmadı) | G17 [ ] |
| F5 | MCU açılırken pinler yüzer | — | 10 kΩ pull-down'lar MOSFET'leri kapalı tutar | `hardware/wiring/README.md` | Kurulmadı | G3 [ ] |
| F6 | Kamera görüntü vermez (≥ 10 sn) | Kare zamanı | İzleme kaybı → heartbeat kesilir → FAILSAFE | `main.py`, `test_lost_camera_closes_the_valve` | Wi-Fi kamerada kısa kopmalar FAILSAFE'i sık tetikleyebilir | G9 [ ] |
| F7 | Kamera donar (aynı kare) | Tekrar eden kare (tam kare karşılaştırması) | Aynı | `test_frozen_camera_closes_the_valve` | Çok sabit sahnede yanlış "donma" olasılığı | G10 [ ] |
| F7b | Akış sağlıksız (düşük FPS, kopmalar, gecikme birikmesi) | Pencere < 5 FPS ya da > 1 sn boşluk | Pencere yargılanmaz (`STREAM_UNUSABLE`); 30 sn sürerse izleme kaybı → FAILSAFE | `streamhealth.py`, `test_streamcam.py` | Eşikler geçici; zayıf Wi-Fi'de sık FAILSAFE olabilir | O3 [ ] |
| F8 | Hayvanlar görünmez (≥ 30 sn) | `n_tracks` < 3 | İzleme kaybı → FAILSAFE | `test_no_animals_visible_closes_the_valve` | Phototaxis ile hayvanlar kadrajdan çıkarsa da tetiklenir (istenen davranış) | G11 [ ] |
| F9 | Dedektör yanlış alarm verir | CUSUM ≥ 7 | Pompa/valf durur, insan bakar | `anomaly.py` | Güvenli tarafta hata; ama sık olursa güven kaybı (P6) | D2 [ ] |
| F10 | Dedektör kirleticiyi kaçırır | — | Alarm yok | — | **Asıl bilimsel risk**; kirletici testleri ölçecek | D4 [ ] |
| F11 | Panelden yetkisiz reset | Ekip girişi + RLS | Kayıt + ACK; valf **açılmaz** | `schema.sql`, `test_dashboard_reset_never_reopens_the_valve` | — | G12 [ ] |
| F12 | Eski (bayat) uzaktan komut | Komut 10 dk'da süresi dolar | Uygulanmaz | `schema.sql` (Konu 6 inceliyor) | — | — |
| F13 | İnternet kopar | Yükleme hatası | Tespit ve valf yerel çalışır; veri SQLite'ta bekler | `telemetry.py`, `test_keeps_records_while_offline...` | Panel bayat veri gösterebilir (Konu 6) | — |
| F14 | Pompa kalkışında 12 V çöker, kart resetlenir | Uptime | 1000 µF; reset olursa FAILSAFE (güvenli) | `hardware/wiring/README.md` | Sık reset = sürekli FAILSAFE | G14 [ ] |
| F15 | Pompa kapalı valfe karşı basar | — | Kural gereği imkânsız: pompa yalnız NORMAL'de | `test_safety.cpp` | Kablolama hatası (pompa/valf pin karışması) | G5, G13 [ ] |
| F16 | Hortum çıkar / hücre sızdırır | Gözle (sızıntı sensörü bilerek yok) | Ana şalter; elektronik ayrı kutuda, damlama döngüsü | rehber 03/04 | Gözetimsiz gece testinde fark edilmez | M4, M5 [ ] |
| F17 | DS18B20 okunmaz | `temp_c` = NaN | Dedektör sıcaklıksız çalışır (telafi zaten kapalı) | `sketch.ino`, `anomaly.py` | Sıcaklık kaynaklı sapma açıklanamaz | O2 [ ] |
| F18 | Su sıcaklığı değişir | `temp_c` | Şimdilik telafi yok; kayıtla ayırt edilir | `anomaly.py` (`q10` kapalı) | Yanlış alarm (P6) | D2 [ ] |
| F19 | Malzeme sızıntısı (PLA/silikon) hayvanları etkiler | B2 testi | Yavaş metrik düşüşü → alarm | — | Baseline'ı bozar | B2 [ ] |
