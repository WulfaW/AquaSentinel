# AquaSentinel: proje belleği

Güncel: **30 Aralık 2026**. Ekibin bildirdiği son yayın tarihi **17 Ocak 2027** (resmî duyuru doğrulanacak). Kısa kurallar ve mimari özeti: [`CLAUDE.md`](CLAUDE.md). Burada karar gerekçeleri, durum ve yapılacaklar var. Gizli bilgi (token, anahtar, şifre, e-posta) bu dosyaya yazılmaz.

## 1. Durum

| Alan | Not |
|---|---|
| Yazılım | UNO Q uygulaması çalışıyor. Karttan Telegram grubuna uyarılar geliyor. |
| Donanım ve sipariş | Arduino UNO Q ekipte vardı. 34 kalem alındı. BC337 üzerinden D7 buzzer FAILSAFE'te ötüyor. D4 butonu bağlı, tam sistem testi bekliyor. 12 V adaptör yok, pompa bağlanmadı. |
| 3B / mekanik | Kerem iki v2 hücre (görünüşe göre 4 ve 5 mm) ve 75×25 mm lam için iki kelepçe bastı. Somunlar, kelepçe ve dört M3×8 vida kuru provada uydu. Sızıntı testi bekliyor. Yalnız somun numunesi basıldı. Cam, silikon ve su denenmedi. Kamera tutucusu basılmadı. |
| Biyoloji ve ölçüm | Kültür tamamen öldü. Yeni *Daphnia magna* aranıyor. Bu düzenekle baseline veya kirletici sonucu yok. |
| Test ve doğrulama | Sızıntı, pompa ve tam sistem güvenlik testleri bekliyor |
| Sunum ve yazılar | Project Hub taslakları (TR/EN), rehberler 01–09; demo videosu yok |

Kritik yol: **alt cam → 2–3 gün kürlenme → 48 saat sızıntı ve malzeme testi → kamera kalibrasyonu ve temiz su kaydı → koşullar uygunsa kirletici testi → demo.** Canlı bulunamazsa videoda açıkça söyleyip güvenlik demosunu çekin.

**Yarışma dosyaları:** [`docs/yarisma/`](docs/yarisma/) — iddialar, yöntem, fiziksel doğrulama, 48 sa formu, risk matrisi, jüri S&C ve [Ocak takvimi](docs/yarisma/takvim.md).

## 2. Takım ve görevler

- **WulfaW** (kullanıcı, depo sahibi): yazılım, test, tedarik. Issue: #2 sipariş, #5 kart, #11 kablolama, #43 demo videosu, #46 temiz su ölçümü, #47 kirletici testleri, #50 valf, #51 kamera, #52 eşit ışıkta baseline, #53 mm/px, #54 reset, #59 Telegram, #60 fail-safe testi.
- **Kerem** (`krmozsy339`): 3B baskı + laboratuvar. #3 Daphnia kültürü, #4 test videoları, #10 hücre baskısı, #55 hücre v2, #56 48 saat sızıntı, #57 kamera tutucusu, #58 kutu revizyonu.
- **Dorukhan** (`Khan-Doruk`): rolü belirsiz, görev yok (#25 eski kişisel liste).
- Araç: **GitHub Issues** (Linear kullanılmıyor). Ana liste #12. Plan: `docs/ekip/gorev-dagilimi.md`. Sipariş listesi: `docs/ekip/siparis-sepeti.md`.

## 3. Kararlar ve gerekçeleri

**Tespit ve dedektör**
- `polarity="color"` (kırmızı − mavi − yerel ortalama, eşik 18, alan 20–600 px @ 960×540, kutu bulanıklığı ~13–15 FPS). Gri/koyu mod kenar, ızgara ve filigranı hayvan sandı.
- Öğrenme **180 pencere = 30 dk** (5 dk çok kısaydı, yanlış alarm). İki taraflı CUSUM: gevşeklik 1, uyarı 4, alarm 7; alarm sıfırlanana kadar kilitli.
- 28 Kas'taki 2 saatlik kayıtta sayı, hız ve aktivite düştü: hayvanlar yan ışığa kaçıp görüş alanından çıktı (**phototaxis**). Çare: eşit, yönsüz ışık (rehber 06, adım 2b).
- `mm_per_px = 0.25` tahmindir; su derinliğine göre ölçek ~1,5× değişir. Gerçek kalibrasyon #53.

**MCU güvenliği** (`app/sketch/safety.h`, testli)
- Açılışta FAILSAFE. Heartbeat 6 sn (3 kaçan). Pompa yalnız NORMAL'de çalışır; ALARM ve FAILSAFE'te durdurma komutu verilir. D5 valf çıkışı ayrıldı.
- `get_pump_quiet_ms` + `pump_settle_s` (8 sn): pompa darbesinden sonra su durulana kadar hız ölçümü yargılanmaz. Darbe örneği: 1 sn / 60 sn (3 sn ≈ 4 mL > hücre).
- Linux: donmuş kare, kamera yok 10 sn, hayvan yok 30 sn → izleme kaybı → heartbeat durur → FAILSAFE.
- **Donanım watchdog'u bilerek yok:** resmî UNO Q belgelerinde sketch tarafında desteği yok, `wdt_*` çağırmak yükleyiciyi yeniden derlemeyi gerektirir. Yerine: bloklamayan döngü, ana şalter ve sigorta. Karta erişince `loader/llext_exports.c` ve belgelere bakılabilir.

**Reset (#54, 30 Kas, `538dbab`):** panelden reset pompayı **başlatmaz**; kart kaydeder ve onaylar (`REMOTE_RESET`, `REMOTE_RESET_ACK`), alarm kilidini yalnızca **cihazdaki düğme** açar (düğmeden sonra dedektör kanıtı temizlenir). Neden: ağdan suyun güvenli olduğu doğrulanamaz. Karta yüklendi; canlı test henüz yapılmadı. **1 Ara (#69):** sketch'teki `request_reset` Bridge fonksiyonu **kaldırıldı** (Linux'tan kilidi açan hiçbir yol yok); alarm kilidi FAILSAFE boyunca korunur, MCU yeniden başlarsa `main.py` alarmı tekrar gönderir. Supabase'deki `request_reset` RPC'si ayrı bir şeydir: panelden isteği kaydeder.

**Elektrik:** 12 V ≥ 2 A → 3 A sigorta → kart VIN (hep açık) ve ana şalter (yalnızca pompa hattı) → tek LR7843 (D6). 1N4007, 100 nF, 1000 µF. DS18B20 ve 4,7 kΩ direnç yok, sıcaklık kaydı ve telafi yok.

**Valf (#50):** Alınmadı. Akışın durması pompanın hortumu sıkmasına bağlı. Suyla denenmedi.

**Kamera (#51):** ESP32-CAM OV5640, AI-Thinker, Wi-Fi MJPEG `:81/stream`, VGA 640×480. Isındığı için XCLK 10 MHz. Her bağlantıda ayarlar otomatik geri yükleniyor. Karttan 6 sn ölçümde ≈10 FPS, 15 sn denemede bir kez 5 sn kopma. Montaj, kalibrasyon ve uzun test bekliyor. Eski tablet (DroidCam) yedek. Rehber: `docs/ekip/08-esp32-cam.md`.

**Malzeme:** [Alınanlar ve eksikler](docs/ekip/siparis-sepeti.md). UNO Q ekipteydi. Ekipte havya, lehim teli ve multimetre var.

- **Robotistan:** sepet 2.791,97 TL. İndirim kodu denenmedi. Ödenen tutar [DOLDUR].
- **Filament:** PLA ve silikon için 48 saat bekletme testi bekliyor (rehber 04).

**Akış hücresi v2 (#55):** üst cam sökülebilir. Alt cam yapışık ve düz (desteksiz baskı). Üst cam, cep tabanında 1,6 × 0,5 mm oluğa önceden kürlenmiş akvaryum silikonu şeridi veya **0,8 mm** kordon ile sızdırır (1 mm kordon %50 ezilirdi) + vidalı kelepçe. Kelepçe 4 M3 × 8 ile 4 kulağa bağlanır (kulaklarda altıgen somun yuvası, tablaya açık); 4 mm hücrede kelepçe 3 mm, 5 mm hücrede 2 mm. 3,5 mm sürümü kaldırıldı. Doğrulanan: 8 STL tek parça ve kapalı, delikler ve oluk ölçüleri tutuyor. **Bilinen riskler (yazıcıda denenecek):** çıkış deliği üstünde 0,6 mm plastik, 2 mm kelepçenin esnemesi, 1,2 mm camın 0,1 mm taşması, **hortum dikenlerinin yatay ve havada basılması (duvar 0,7 mm)**.

**İncelemeler:** ChatGPT ve Codex bulguları depoyla karşılaştırıldı. Reddedilenler: pompa için hızlı diyot (PWM yok), sızıntı sensörü, ayrı E-stop. Kabul edilenler: üst camı sökülebilir yapma, mesh/kordon/kulak düzeltmeleri, 100 nF, makaron, yedek sigorta, ana şalteri aktüatör hattına alma.

## 4. Yapılanlar (özet)

- Kart kuruldu (ssh anahtarı, Tailscale), uygulama karta yüklü ve çalışıyor (önceki tablet denemesinde kamera kapalıyken izleme kaybı → FAILSAFE normal).
- Dashboard: v0 tasarımı birleştirildi (PR #48, #49), yazı boyutları ve Inter/JetBrains Mono yüklendi, Next 16.4.6 (güvenlik yaması), ekip girişi ve reset akışı, Vercel canlı.
- Güvenlik kodu ve testleri (bkz. 3), karta yükleme (`scripts/deploy_board.py`).
- Dokümanlar: yarışma dosyaları `docs/yarisma/` (1 Ara), rehberler 01–09, wiring README, mimari (MCU kilitlenmesi ve watchdog notu), sipariş listesi, görev dağılımı, ChatGPT inceleme notları.
- Hücre v2 + numuneler, oluşturma betiğine tek parça kontrolü.

## 5. Yapılacaklar (öncelik sırası)

1. **Eksikler:** 12 V ≥ 2 A adaptör (5,5×2,1 mm, ortası +), 75×25 mm lam, küf önleyicisiz silikon, ~200 µm ağ, 3 m 3×5 mm silikon hortum.
2. Yeni *Daphnia magna* bul.
3. Kerem: kamera tutucusu, cam ve silikon, sızıntı testi (#56).
4. Pompa ve buton testi (#11), güvenli mod (#60), mm/px (#53), temiz su (#52).
5. Panelde seçili aralıkta veri yoksa uyarı, KiCad şemasını güncelleme (KiCad kurulu olmalı), Project Hub yazısını yeni gerçeklere göre gözden geçirme (düzeltilecek cümleler `docs/yarisma/iddialar.md` §4), resmî site adresi.

## 6. Riskler

- **Kültür kaybı:** sağlıklı hayvan olmadan biyolojik ölçüm yapılamaz.
- Pompa bağlı değil. 12 V adaptör ve su testi bekliyor.
- Hücrenin sızdırmazlığı denenmedi.
- Kirletici testleri için laboratuvar/öğretmen desteği belirsiz (OECD 202 karşılaştırması).

## 7. Bilgiler (gizli değil)

- Kart: `arduino@192.168.0.140` (ssh anahtarı), uygulama `~/ArduinoApps/aquasentinel`, konteyner `aquasentinel-main-1`, `data/config.json` kartta (deploy ayarları korur: eşik, polarity, kamera kaynağı, `learn_windows`, `mm_per_px`). Cihaz adı `lab-1`; cihaz sırrı bu bilgisayarda `~/.aquasentinel/`, depoda yok.
- Supabase proje `aqlsjwmlqecarfrqvooz`, tablo `team_members`, RPC `request_reset` (yalnızca isteği kaydeder; MCU'da karşılığı yok). Vercel: `aquasentinel-wulfas-projects.vercel.app`.
- Git yazarı bu bilgisayarda "Khan-Doruk". Kullanıcı WulfaW.

## 8. Açık sorular

Dorukhan'ın rolü · resmî site adresi · kirletici testinin yeri.

## 9. Oturum devri (geçmiş notlar, 1–16 Aralık 2026)

Bulut (Claude Projects) oturumu bitti, local Claude Code'a geçildi. **Ayrıntılı devir: [`PROJECT_HANDOFF.md`](PROJECT_HANDOFF.md)** (merge edilen PR'lar #62–#71, #73–#75 ve commit'leri, testler, doğrulanmamışlar, görevler).

- **İlk iş:** yalnızca taslak PR #72'yi (Kerem üretim paketi, dal `claude/project-thread-ygspex` @ `9162c81`) güncel main'e göre tamamla; sonra 1 Ara birleşmelerini karta yükle.
- **Mekanik tasarım donduruldu.** Yeni parça/yeniden tasarım yok; yalnız ölçüme göre parametre güncellemesi ve üretim paketi.
- **Filament:** varsayılan PLA (hücre dahil); PETG yalnız PLA numunesi sızdırırsa (ChatGPT'nin PETG önerisi bütçe dışı, reddedildi).
- **Çalışma tercihleri:** token tasarrufu (paralel çok ajan açma), Ponytail kullan, Codex ile bağımsız denetim, mevcut tasarımları yeniden üretme, doğrulanmamışı kesin gibi sunma.
- **Supabase:** 1 Ara şema güncellemesi canlıda (doğrulandı). Kullanıcı: yeni kullanıcı kaydını kapatmayı doğrulamalı.
- **CUSUM:** mevcut eşiklerle tahmini ~1 yanlış alarm/gün [SİM]; eşik ≥ 48 sa temiz su kaydıyla belirlenecek. 28 Kas düşüşünün nedeni belirsiz (yalnız phototaxis değil); açık soru: 11:45–11:57 arası ne değişti.
- **#72 tamamlandı (1 Ara akşam, local):** `hardware/production/FINAL_PRINT_PACKAGE/` (+ zip) Kerem için hazır, her şey PLA (~570 g, 740 g payla). Codex denetimi: kutu vidası M3×20 → **M3×25**, tepsi köşe vidası M3×10 → **M3×12** (BOM #21 güncellendi, alındı). Ayrıntı: `PROJECT_HANDOFF.md` §16.
- **16 Ara:** D4184 modülü Robotistan'da tükendi → **LR7843**; tek `+` ucu, optokuplörlü sinyal, klemensler lehimlenecek; kartla denenmedi. KiCad şemasında ad hâlâ D4184 (aynı üç güç ağı).
- **16 Ara karar:** kamera ESP32-CAM OV5640, tablet yedek. Liste: `docs/ekip/siparis-sepeti.md`.
