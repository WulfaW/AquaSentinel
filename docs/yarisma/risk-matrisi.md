# Risk matrisi ve arıza senaryoları

**Güncel: 30 Aralık 2026.** A bölümünde 17 Ocak 2027 yayınına (ekip bildirimi, resmî duyuru doğrulanacak) yetişme riskleri, B bölümünde çalışma sırasındaki arızalar var. Yanıtlar koddan ve testlerden gelir; fiziksel kanıt için [`fiziksel-dogrulama.md`](fiziksel-dogrulama.md) kullanılır.

Puanlama: Olasılık (O) ve Etki (E) 1–5; Skor = O × E. **≥ 15 kırmızı**, 8–14 sarı, ≤ 7 yeşil. Puanlar ekip tahminidir, ölçüm değildir.

## A · Proje riskleri

| # | Risk | O | E | Skor | Önlem | Tetikleyici / karar tarihi | Sahip |
|---|---|---|---|---|---|---|---|
| P1 | Eksikler gecikir, montaj ve çekim kayar | 4 | 5 | **20** | [Eksikleri](../ekip/siparis-sepeti.md) al. 12 V adaptör bekleniyor, pompa bağlı değil | 1–6 Oca | WulfaW |
| P2 | **Kültür tamamen öldü** | — | — | Gerçekleşti | Yeni *Daphnia magna* aranıyor. Canlı yoksa açıkça canlısız güvenlik demosu çek; baseline ve kirletici sonucu verme | 12 Oca | WulfaW |
| P3 | Hücre v2 sızdırır / lam uymaz | 3 | 4 | 12 | İki hücre ve iki kelepçe basıldı. Kuru prova geçti. 75×25 mm lamı ölç, silikonu kürle, 48 sa sızıntı ve malzeme testi yap | M0, M1 sonucu | Kerem |
| P4 | Durmuş pompadan su geçer | 3 | 3 | 9 | Valf yok, D5 boş. Pompa durunca akışı suyla ölç; sonucu [iddialara](iddialar.md) işle | Pompa bağlanınca | WulfaW |
| P5 | ESP32-CAM odak tutmaz veya yayın kesilir | 3 | 3 | 9 | 15 sn'de bir kez 5 sn kesildi. Tutucuyu bas, kalibre et ve uzun kayıt al. Tablet (DroidCam) yedek | 7–11 Oca | WulfaW |
| P6 | Temiz su baseline'ında yanlış alarm çok (sentetik çalışma: 28 Kas'taki pencere korelasyonuyla bugünkü eşiklerde **günde ~1 alarm** beklenir, [`cusum-calismasi.md`](../bilim/cusum-calismasi.md)) | 4 | 4 | **16** | Önce ışık/sıcaklık düzeni; eşikleri **yalnızca** baseline verisiyle ve ayrı veriyle doğrulayarak ayarla | D2 sonucu | WulfaW, Konu 2 |
| P7 | Kirletici testi için laboratuvar desteği yok | 3 | 3 | 9 | Hiçbir kirletici maruziyeti, sorumlu bir öğretmen/laboratuvar sorumlusunun onayı ve atık kuralları (rehber 07) olmadan yapılmaz. Onay yoksa kirletici koşuları yapılmaz ve OECD 202 kısmı "yapılamadı" diye dürüstçe yazılır | 12 Oca | WulfaW |
| P8 | Yanlış/abartılı iddia yayında kalır (jüri güveni) | 3 | 4 | 12 | [`iddialar.md`](iddialar.md) §4 tablosu, yayın öncesi kapı | 16 Oca gözden geçirme | WulfaW |
| P9 | Depoda gizli anahtar sızıntısı (repo public olacak) | 2 | 5 | 10 | CI `check-secrets.sh`, Konu 6 denetimi, `.env` git-ignored | Yayından önce son tarama | WulfaW |
| P10 | Demo videosu son güne kalır | 3 | 4 | 12 | Kartsız prova (rehber 05), kart ve kuru prova çekimleri | 12–15 Oca | WulfaW |
| P13 | LR7843 modülünün optokuplörü 3,3 V pinle yeterince sürülmez → MOSFET tam açılmaz, pompa zayıf | 2 | 3 | 6 | Kontrol E5 (`+`/`LOAD` ≥ 11 V); olmazsa NPN ile sürme, kod değişmez | #11 kablolama günü | WulfaW |
| P14 | Test sırasında yanlış sürüm kaydedilir | 3 | 3 | 9 | Uygulama kartta çalışıyor. Her testte kullanılan commit’i forma yaz | Kablolamadan önce | WulfaW |
| P12 | Dorukhan'ın rolü belirsiz → iş yükü iki kişide | 4 | 2 | 8 | Analiz (rehber 06/07) ya da demo videosu önerilebilir | 1 Oca | WulfaW |

## B · Arıza senaryoları (FMEA, kısa)

Ayrıntılı arıza enjeksiyonu adımları ve senaryo denetimi: [`docs/mcu-fault-injection-plan.md`](../mcu-fault-injection-plan.md) (Konu 1, #69). Aşağıdaki tablo jüri ve yazı için özettir.

| # | Arıza | Algılama | Beklenen yanıt | Kaynak (kod/test) | Kalan risk | Fiziksel kanıt |
|---|---|---|---|---|---|---|
| F1 | Linux uygulaması çöker / donar | Heartbeat 6 sn gelmez | MCU → FAILSAFE: pompa çıkışı kapalı, FAIL + buzzer | `safety.h` `tick()`, `test_safety.cpp` | — | G6 [ ] |
| F2 | Linux yeniden başlar | Heartbeat kesilir; açılışta da düğme bekler | FAILSAFE, insan reseti gerekir; alarm varsa kilit korunur ve Linux dönünce ALARM görünür | aynı, `alarm_survives_a_linux_freeze` | — | G7 [ ] |
| F2b | MCU yeniden başlar (enerji dalgalanması, yükleme) | Açılış FAILSAFE | Kilit silinir; `main.py` dedektör hâlâ alarmdaysa alarmı tekrar gönderir | `test_alarm_is_repeated_after_an_mcu_restart` | — | G7b [ ] |
| F3 | 12 V elektrik kesintisi | — | Pompa enerjisiz kalır; dönüşte MCU FAILSAFE'te açılır | `safety.h` başlangıç durumu | Sızıntı ölçülmedi | G8 [ ] |
| F4 | **MCU kilitlenir** (yazılım hatası) | MCU tarafında yok: **donanım watchdog'u yok**; Linux `get_state` zaman aşımında `MCU link error` loglar | Çıkışlar son durumda kalabilir (NORMAL'deyse pompa açık). Önlem: döngü bloklamaz, çıkışlar her döngüde yazılır; elle **ana şalter** | `docs/architecture.md`, fault injection planı S6 | **Kırmızı kalan risk.** Konu 1 (1 Ara) sketch için watchdog API'si bulamadı; yarışma metninde açıkça yazılmalı. Öneri: art arda `MCU link error` → Telegram uyarısı (yapılmadı) | G17 [ ] |
| F5 | MCU açılırken pinler yüzer | — | 10 kΩ pull-down'lar MOSFET'leri kapalı tutar | `hardware/wiring/README.md` | Kurulmadı | G3 [ ] |
| F6 | Kamera görüntü vermez (≥ 10 sn) | Kare zamanı | İzleme kaybı → heartbeat kesilir → FAILSAFE | `main.py`, `test_lost_camera_closes_the_valve` | Wi-Fi kamerada kısa kopmalar FAILSAFE'i sık tetikleyebilir | G9 [ ] |
| F7 | Kamera donar (aynı kare) | Tekrar eden kare (tam kare karşılaştırması) | Aynı | `test_frozen_camera_closes_the_valve` | Çok sabit sahnede yanlış "donma" olasılığı | G10 [ ] |
| F7b | Akış sağlıksız (düşük FPS, kopmalar, gecikme birikmesi) | Pencere < 5 FPS ya da > 1 sn boşluk | Pencere yargılanmaz (`STREAM_UNUSABLE`); 30 sn sürerse izleme kaybı → FAILSAFE | `streamhealth.py`, `test_streamcam.py` | Eşikler geçici; zayıf Wi-Fi'de sık FAILSAFE olabilir | O3 [ ] |
| F8 | Hayvanlar görünmez (≥ 30 sn) | `n_tracks` < 3 | İzleme kaybı → FAILSAFE | `test_no_animals_visible_closes_the_valve` | Phototaxis ile hayvanlar kadrajdan çıkarsa da tetiklenir (istenen davranış) | G11 [ ] |
| F9 | Dedektör yanlış alarm verir | CUSUM ≥ 7 | Pompa durdurma komutu verilir, insan bakar | `anomaly.py` | Güvenli tarafta hata; ama sık olursa güven kaybı (P6) | D2 [ ] |
| F10 | Dedektör kirleticiyi kaçırır | — | Alarm yok | — | **Asıl bilimsel risk**; kirletici testleri ölçecek | D4 [ ] |
| F11 | Panelden yetkisiz reset | Ekip girişi + RLS | Kayıt + ACK; pompa yeniden **başlamaz** | `schema.sql`, `test_dashboard_reset_never_reopens_the_valve` | — | G12 [ ] |
| F12 | Eski (bayat) uzaktan komut | Komut 10 dk'da süresi dolar | Uygulanmaz | `schema.sql` (Konu 6 inceliyor) | — | — |
| F13 | İnternet kopar | Yükleme hatası | Tespit ve pompa kontrolü yerel çalışır; veri SQLite'ta bekler | `telemetry.py`, `test_keeps_records_while_offline...` | Panel bayat veri gösterebilir (Konu 6) | — |
| F14 | Pompa kalkışında 12 V çöker, kart resetlenir | Uptime | 1000 µF; reset olursa FAILSAFE (güvenli) | `hardware/wiring/README.md` | Sık reset = sürekli FAILSAFE | G14 [ ] |
| F15 | Pompa durduğu halde akış sürer | Çıkışı gözle | Şalterle pompa beslemesini kes, su kaynağını ayır | Suyla test bekliyor | Bağımsız valf yok | G5, G13 [ ] |
| F16 | Hortum çıkar / hücre sızdırır | Gözle (sızıntı sensörü bilerek yok) | Ana şalter; elektronik ayrı kutuda, damlama döngüsü | rehber 03/04 | Gözetimsiz gece testinde fark edilmez | M4, M5 [ ] |
| F17 | DS18B20 takılı değil | Sıcaklık kaydı yok | Dedektör sıcaklıksız çalışır | `sketch.ino`, `anomaly.py` | Sıcaklık kaynaklı sapma açıklanamaz | Uygulanmaz |
| F18 | Su sıcaklığı değişir | Haricî ölçüm gerekir | Telafi kapalı | `anomaly.py` | Yanlış alarm (P6) | D2 [ ] |
| F19 | Malzeme sızıntısı (PLA/silikon) hayvanları etkiler | B2 testi | Yavaş metrik düşüşü → alarm | — | Baseline'ı bozar | B2 [ ] |
