# Fiziksel doğrulama checklist'i

Yazılım testleri geçti diye donanım doğrulanmış sayılmaz. Bu liste, [`iddialar.md`](iddialar.md) §3'teki her iddianın **gerçek donanımda** nasıl kanıtlanacağını sıralar. Bir satır ancak "Kanıt" sütunu dolunca işaretlenir.

- Sıra önemli: **G** (güvenlik) satırları, hayvan ve su sisteme girmeden önce geçmelidir.
- Ayrıntılı arıza enjeksiyonu (T1–T10: MCU kilitlenmesi, Linux çökmesi, yeniden başlatma, enerji kesintisi, bağlantı kaybı, bayat komut): [`docs/mcu-fault-injection-plan.md`](../mcu-fault-injection-plan.md). Kamera akışı testleri: [`docs/camera-stream-tests.md`](../camera-stream-tests.md). Elektrik kontrolleri (E1–E…): [`hardware/wiring/README.md`](../../hardware/wiring/README.md) ve [rehber 09](../ekip/09-elektronik-montaj.md). Burada yalnızca yarışma için kanıtlanması gereken asgari set var.
- **Önce:** karttaki sürümü doğrulayın (`scripts/deploy_board.py`) ve commit'i her forma yazın; yoksa eski davranış ölçülebilir.
- Kablolama adımları: [rehber 03](../ekip/03-kablolama.md); hücre: [rehber 04](../ekip/04-akis-hucresi.md).

Durum: `[ ]` yapılmadı · `[x]` geçti · `[!]` kaldı (not yaz, silme).

## G · Elektrik ve güvenlik (hayvansız, susuz ya da yalnız suyla)

| # | Test | Geçme ölçütü | Kanıt | Issue | Durum |
|---|---|---|---|---|---|
| G1 | Enerji vermeden önce 12 V ile GND arasında kısa devre yok, sigorta takılı | Multimetre > 1 kΩ | Foto + değer | #11 | [ ] |
| G2 | Kart VIN'den 12 V ile açılır, ana şalter kapalıyken pompa hattında gerilim yok | 0 V | Ölçüm | #11 | [ ] |
| G3 | Açılışta (sketch yüklenmeden ve yüklenirken) pompa durur | Pompa hiç enerjilenmez | Video (açılış anı) | #60 | [ ] |
| G4 | Açılışta MCU FAILSAFE, LED matriste **FAIL** | Düğmeye basılana kadar pompa çıkışı kapalı | Video | #60 | [ ] |
| G5 | Düğme + taze heartbeat → NORMAL, pompa darbeleri başlar | Düğmesiz açılmaz | Video | #60 | [ ] |
| G6 | Uygulamayı durdur (`docker stop` / App Lab stop) | ≤ 6 sn'de pompa durur, FAIL | Kronometreli video, 3 tekrar | #60 | [ ] |
| G7 | Linux'u yeniden başlat (`sudo reboot`) | Pompa açılış boyunca kapalı, açılınca da FAILSAFE'te kalır | Video | #60 | [ ] |
| G7a | ALARM varken uygulamayı durdur, sonra başlat | FAILSAFE olur; Linux dönünce yeniden **ALARM** (düğmeye basmadan NORMAL'e dönmez) | Video | #60 | [ ] |
| G7b | ALARM varken MCU'yu yeniden başlat (sketch yeniden yükle) | Açılış FAILSAFE, ardından `main.py` alarmı tekrar gönderir → ALARM | Video + log | #60 | [ ] |
| G8 | 12 V fişini çek, geri tak | Kesintide pompa enerjisiz kalır, geri gelince FAILSAFE | Video | #60 | [ ] |
| G9 | Kamera akışını kes (ESP32-CAM yayınını durdur) | Pompa **≤ 20 sn** içinde durur (10 sn kamera zaman aşımı + 6 sn heartbeat + döngü ve heartbeat aralığı payı); ayrıca iki ara süre ayrı yazılır: kesme → logda "monitoring lost", log → FAIL | Kronometreli video + log | #60 | [ ] |
| G10 | Kamerayı dondur (aynı kareyi tekrarla ya da lensi kapat) | Donma algılanır | Video + log | #60 | [ ] |
| G11 | Hayvan yok (boş hücre) 30 sn | İzleme kaybı → pompa durur | Log | #60 | [ ] |
| G12 | Dashboard'dan reset iste (alarm varken) | Pompa **kapalı kalır**; `REMOTE_RESET` ve `REMOTE_RESET_ACK` kaydı | Ekran + video | #54 | [ ] |
| G13 | Dedektör ALARM (`raise_alarm` ya da kirletici) | Pompa durur, buzzer + matris; yalnızca düğme açar | Video | #60 | [ ] |
| G14 | Pompa kalkışında 12 V çökmesi kartı resetlemez | 50 ardışık darbe, kart açık kalır | Log (uptime) | #11 | [ ] |
| G16 | Ana şalter kapalı → pompa durur, kart açık kalır | Elle kesme çalışır | Video | #11 | [ ] |
| G16b | Pompa çalışırken LR7843 `+`/`LOAD` gerilimi (3,3 V tetikleme) | ≥ 11 V, modül serin | Multimetre değeri | #11 (kontrol E5) | [ ] |
| G17 | MCU kilitlenmesi (test sketch'inde sonsuz döngü, **ayrı test uygulamasıyla**) | Ne olduğu gözlenir ve yazılır (watchdog yok; beklenen: çıkışlar son durumda kalır → şalter gerekir) | Not | Konu 1 | [ ] |

**Bu kurulum:** D5 valf çıkışı boş. G3 ve G6–G13'te pompa çıkışını, motoru ve su akışını ayrı kaydedin. Pompa bağlı değil; durmuş pompadan su geçişi henüz sınanmadı. [DOLDUR: sonuç]

## M · Mekanik ve sızdırmazlık

| # | Test | Geçme ölçütü | Kanıt | Issue | Durum |
|---|---|---|---|---|---|
| M0 | Elinizdeki cam lamı kumpasla ölç (uzunluk, genişlik, kalınlık) ve STL setini seç | 75 × 25 → `stl/v2/`; 76 × 26 → `stl/v2/slide_76x26/` | Ölçüm + seçilen klasör | #55 | [ ] |
| M1 | Yalnız somun numunesi basıldı | Kuru provada somunlar, kelepçe ve dört M3×8 vida uydu. Diğer numuneler atlandı. | [DOLDUR: fotoğraf] | #55 | [ ] |
| M2 | Hücre v2 (4 ve/veya 5 mm) + kelepçe basıldı | Çatlak, delaminasyon yok; diken sağlam | Foto | #10, #55 | [ ] |
| M3 | Üst cam takıp sök, 5 kez | Cam kırılmaz, conta yerinde kalır | Not | #55 | [ ] |
| M4 | Suyla 48 sa sızıntı (hayvansız) | Damla yok, kâğıt havlu kuru | [48 sa formu](dayanim-testi-48s.md) | #56 | [ ] |
| M5 | Pompa darbesiyle 1 sa | Hortum çıkmaz, kabarcık birikmez | Video | #56 | [ ] |
| M6 | Kamera tutucusu (`hardware/camera-holder/`, 22–155 mm): kamera yüksekliğinde sabitlenir, 1 sa sonra odak kaymaz | Aynı mm/px (± %2) | İki fotoğraf + cetvel | #57 | [ ] |

## B · Biyoloji

| # | Test | Geçme ölçütü | Kanıt | Issue | Durum |
|---|---|---|---|---|---|
| B1 | Kültür sağlıklı | Ölüm < %10/hafta, yavru var, koku yok | Not + foto | #3 | [ ] |
| B2 | Malzeme bekletme: basılı parça + kürlenmiş silikon bekletilmiş suda 48 sa, 5–10 hayvan, aynı sayıda hayvanla kontrol kabı | Kontrolde hareketsiz + ölü ≤ %10 (değilse test geçersiz, tekrar); test grubunda hareketsiz + ölü ≤ %10 **ve** kontrolden en fazla 1 hayvan fazla | [48 sa formu](dayanim-testi-48s.md) | #56 | [ ] |
| B3 | Hücrede 24 sa (akışlı, temiz su) | Hareketsiz ≤ %10 | Sayım | #46 | [ ] |

## O · Ölçüm ve kalibrasyon

| # | Test | Geçme ölçütü | Kanıt | Issue | Durum |
|---|---|---|---|---|---|
| O1 | mm/px: cetvel hücre derinliğinde, kamera son yüksekliğinde | Değer `config.json`'a yazıldı | Foto + `vision/calibrate.py` çıktısı | #53 | [ ] |
| O2 | DS18B20 ve 4,7 kΩ direnç alınmadı | Atla | — | #11 | Uygulanmaz |
| O3 | Gerçek FPS ve gecikme (seçilen kamerayla) | FPS ≥ 10 sürekli; kopmada yeniden bağlanır | Log | #51, Konu 5 | [ ] |
| O4 | Akış: tam akış (ml/dk) ve boya gecikmesi | Değerler rehber 06'ya yazıldı | Not | #46 | [ ] |
| O5 | Eşit ışık: hayvanlar 15 dk'da bir uca toplanmıyor | `mean_y` ve gözlem | Not + CSV | #52 | [ ] |

## D · Dayanım ve deney

| # | Test | Geçme ölçütü | Kanıt | Issue | Durum |
|---|---|---|---|---|---|
| D1 | **48 sa sürekli çalışma** (temiz su, hayvanlı) | Bkz. form | [48 sa formu](dayanim-testi-48s.md) | #46, #52 | [ ] |
| D2 | Temiz su baseline'ı (≥ 24 sa), yanlış alarm sayısı | Bkz. [`bilimsel-yontem.md`](bilimsel-yontem.md) §4 | CSV + `vision/baseline_report.py` | #46 | [ ] |
| D3 | Sahte değişim × 2 | Alarm yok | CSV + not | #47 | [ ] |
| D4 | NaCl koşuları (0,5× / 1× / 2× EC50, her biri ≥ 2) | Tüm sonuçlar raporlandı | CSV + not | #47 | [ ] |
| D5 | Telegram alarm mesajı geldi (kurulursa) | Mesaj + fotoğraf | Ekran | #59 | [ ] |
| D6 | Demo videosu (rehber 05) | Tam senaryo tek seferde ya da dürüst kurgu | Video | #43 | [ ] |

## Yayın öncesi kontrol (16–17 Ocak)

- [ ] Gösterilen güvenlik testlerinin gerçek sonuçları kaydedildi. Tam sistem iddiası için G3–G13 geçti
- [ ] Canlı koşusu varsa M4 ve B2 geçti. Canlı yoksa bunu videoda söyledik ve yapılmayan testleri işaretledik.
- [ ] Canlı koşusu varsa D1 ya da en azından D2 tamamlandı; süre kısa kaldıysa yazıda gerçek süre yazıyor
- [ ] [`iddialar.md`](iddialar.md) §4'teki tüm ifadeler düzeltildi
- [ ] Yazıdaki her sayı bir CSV'ye ya da forma bağlanabiliyor
