# AquaSentinel: proje belleği

Güncel: **1 Aralık 2026** (son tarih ve Project Hub yayını **17 Ocak 2027**: 30 Aralık'tan uzatıldı, 18 Ara'da ekip bildirdi). Kısa kurallar ve mimari özeti: [`CLAUDE.md`](CLAUDE.md). Burada karar gerekçeleri, durum ve yapılacaklar var. Gizli bilgi (token, anahtar, şifre, e-posta) bu dosyaya yazılmaz.

## 1. Durum (yaklaşık %35–40)

| Alan | ~% | Not |
|---|---|---|
| Yazılım | 85–90 | Görüntü işleme, dedektör, MCU güvenliği, Supabase, dashboard, reset, 118 Python testi + 2641 MCU kontrolü (32 test), CI yeşil, karta yüklü (1 Ara). Kalan: gerçek baseline, mm/px kalibrasyonu, Telegram |
| Donanım ve sipariş | 15 | BOM v3 ve fiyatlar kesin; **hiçbir şey sipariş edilmedi**; çek kayıp; valf ve kamera kararları açık |
| 3B / mekanik | 35 | Hücre v2 + 4 numune tasarlandı ve doğrulandı; **hiçbir şey basılmadı** |
| Biyoloji ve ölçüm | 10 | Kültür var ama **zorda** (bkz. 6); temiz su baseline'ı ve kirletici testleri yok |
| Test ve doğrulama | 5 | 48 saat sızıntı, fail-safe gösterimi, canlı Daphnia testi yok |
| Sunum ve yazılar | 35 | Project Hub taslakları (TR/EN), rehberler 01–08; demo videosu yok |

Kritik yol: **sipariş → parça gelir → montaj → baseline (≥ 48 saat) → kirletici testleri → demo videosu.** Sipariş geciktikçe 30 Aralık riske girer.

**Yarışma dosyaları (1 Ara):** [`docs/yarisma/`](docs/yarisma/) — doğrulanmış/doğrulanmamış iddialar (`iddialar.md`, yazıya giren her cümle buna dayanır), bilimsel yöntem, fiziksel doğrulama checklist'i, 48 sa formu, risk matrisi + FMEA, jüri S&C, takvim (sipariş **en geç 5–6 Ara**, feature freeze 14 Ara, yayın öncesi kapı 29 Ara, B planı). 1–2 Aralık'ta yedi konu (MCU, CV/CUSUM, mekanik, elektronik, kamera, dashboard, doküman) ayrı dallarda/PR'larda; birleşince `iddialar.md` ve `risk-matrisi.md` güncellenmeli.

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
- Açılışta FAILSAFE. Heartbeat 6 sn (3 kaçan). Pompa **yalnızca NORMAL'de**: peristaltik pompa kapalı valfe karşı basınç yapar, o yüzden ALARM'da da durur. Valf giriş tarafında, pompadan önce.
- `get_pump_quiet_ms` + `pump_settle_s` (8 sn): pompa darbesinden sonra su durulana kadar hız ölçümü yargılanmaz. Darbe örneği: 1 sn / 60 sn (3 sn ≈ 4 mL > hücre).
- Linux: donmuş kare, kamera yok 10 sn, hayvan yok 30 sn → izleme kaybı → heartbeat durur → FAILSAFE.
- **Donanım watchdog'u bilerek yok:** resmî UNO Q belgelerinde sketch tarafında desteği yok, `wdt_*` çağırmak yükleyiciyi yeniden derlemeyi gerektirir. Yerine: bloklamayan döngü, ana şalter ve sigorta. Karta erişince `loader/llext_exports.c` ve belgelere bakılabilir.

**Reset (#54, 30 Kas, `538dbab`):** panelden reset valfi **açmaz**; kart kaydeder ve onaylar (`REMOTE_RESET`, `REMOTE_RESET_ACK`), vanayı yalnızca **cihazdaki düğme** açar (düğmeden sonra dedektör kanıtı temizlenir). Neden: ağdan suyun güvenli olduğu doğrulanamaz. Karta yüklendi; canlı test henüz yapılmadı. **1 Ara (#69):** sketch'teki `request_reset` Bridge fonksiyonu **kaldırıldı** (Linux'tan valf açan hiçbir yol yok); alarm kilidi FAILSAFE boyunca korunur, MCU yeniden başlarsa `main.py` alarmı tekrar gönderir. Supabase'deki `request_reset` RPC'si ayrı bir şeydir: panelden isteği kaydeder.

**Elektrik:** 12 V 3 A → 3 A sigorta → kart VIN (hep açık) ve ana şalter (**yalnızca pompa/valf hattı**: Linux aniden kesilmez) → 3× D4184 (valf D5, pompa D6, 1 yedek). Diyot 1N4007 (pompa PWM'siz aç/kapa sürülüyor; Schottky gereksiz). 100 nF, 1000 µF, buzzer transistörüne 10 kΩ taban pull-down. KiCad resmi bu eklemelerden geride; tablo doğru (`hardware/wiring/README.md`).

**Valf (#50, beklemede):** pilot/diyafram tipi (≥ 0,02 MPa) valf yerçekimi/emiş akışında açılmaz, **alınmaz**. direnc.net 2W-025-08 pirinç (bakır Daphnia'ya zehirli), elendi. Royal Green 12 V 1/4" plastik NC valf (2.150 TL) için üç soru: doğrudan etkili mi, 0 bar'da açılır mı, bakır/pirinç yok mu. İyi cevap yoksa valf alınmaz, pompanın kendi tıkaması tek kapama olur ve valf güvenlik iddiası yapılmaz. Robotistan'da 12 V itme-çekme solenoid yok; kendi pinch valfimiz denenmemiş, elendi.

**Kamera (#51, beklemede):** şimdilik tablet (DroidCam). Yedek: ESP32-CAM OV5640 (Robotistan 25288, 1.012,03 TL) + FTDI (99,41 TL), beslemesi evdeki 5 V / 2 A USB adaptör (LM2596 yok). Kamera 8–12 cm yükseklikte (minimum net odak). Robotistan'dan odak, FPS ve çek koşulları cevabı gelmeden sipariş yok; uygun çıkmazsa tabletle devam. Rehber: `docs/ekip/08-esp32-cam.md` (Espressif CameraWebServer örneği, kendi firmware'imiz yok).

**Malzeme:** BOM v3, kategori listesi `docs/ekip/siparis-sepeti.md`: Robotistan sepeti **≈1.060,21 TL**, WulfaW fiyatları tek tek doğruladı. Alınmayanlar: ayrı E-stop (şalter yeter), sızıntı sensörü, 1N5822, ESP32-CAM-MB, basınç tahliye T'si, NTC yedek. Robotistan'da olmayanlar (3 A adaptör, tracing pad, 3×5 hortum, bağlantılar, akvaryum silikonu, mesh, cam lam, sigorta tutucu, kablo) başka yerden. Ekipte havya, lehim teli, multimetre **var**.
- **Hediye çeki (50 USD ≈ 2.500 TL) kayıp:** Kerem odasında, yerini bilmiyor. Çözüm: Kerem'in kendi e-postasından Robotistan'a yazmak (çek yeniden iletme, TL karşılığı, son kullanma, bölünebilir mi, ücretsiz kargo). Çek bulunamazsa kamera kiti alınmaz; kritik parçalar (pompa, MOSFET) önce alınır.
- **PETG yok, fazladan para yok:** numuneler ve ilk hücre eldeki doğal/düz renk **PLA** ile basılabilir; renkli, parlayan, metal/karbon katkılı, ABS/ASA, reçine yok. Her durumda 48 saat bekletme testi (rehber 04). PETG linki: Robotistan Fibromast şeffaf 1 kg, 743,79 TL (çek kalırsa).

**Akış hücresi v2 (#55):** üst cam sökülebilir. Alt cam yapışık ve düz (desteksiz baskı). Üst cam, cep tabanında 1,6 × 0,5 mm oluğa önceden kürlenmiş akvaryum silikonu şeridi veya **0,8 mm** kordon ile sızdırır (1 mm kordon %50 ezilirdi) + vidalı kelepçe. Kelepçe 4 M3 × 8 ile 4 kulağa bağlanır (kulaklarda altıgen somun yuvası, tablaya açık); 4 mm hücrede kelepçe 3 mm, 5 mm hücrede 2 mm. 3,5 mm sürümü kaldırıldı. Doğrulanan: 8 STL tek parça ve kapalı, delikler ve oluk ölçüleri tutuyor. **Bilinen riskler (yazıcıda denenecek):** çıkış deliği üstünde 0,6 mm plastik, 2 mm kelepçenin esnemesi, 1,2 mm camın 0,1 mm taşması, **hortum dikenlerinin yatay ve havada basılması (duvar 0,7 mm)**.

**İncelemeler:** ChatGPT ve Codex bulguları depoyla karşılaştırıldı. Reddedilenler: pompa için hızlı diyot (PWM yok), sızıntı sensörü, ayrı E-stop. Kabul edilenler: üst camı sökülebilir yapma, mesh/kordon/kulak düzeltmeleri, M-M jumper, 100 nF, makaron, yedek BC337/sigorta/buzzer, ana şalteri aktüatör hattına alma.

## 4. Yapılanlar (özet)

- Kart kuruldu (ssh anahtarı, Tailscale), uygulama karta yüklü ve çalışıyor (tablet kapalıyken izleme kaybı → FAILSAFE normal).
- Dashboard: v0 tasarımı birleştirildi (PR #48, #49), yazı boyutları ve Inter/JetBrains Mono yüklendi, Next 16.4.6 (güvenlik yaması), ekip girişi ve reset akışı, Vercel canlı.
- Güvenlik kodu ve testleri (bkz. 3), karta yükleme (`scripts/deploy_board.py`).
- Dokümanlar: yarışma dosyaları `docs/yarisma/` (1 Ara), rehberler 01–08, wiring README, mimari (MCU kilitlenmesi ve watchdog notu), sipariş listesi, görev dağılımı, ChatGPT inceleme notları.
- Hücre v2 + numuneler, oluşturma betiğine tek parça kontrolü.

## 5. Yapılacaklar (öncelik sırası)

1. **Sipariş:** çek bulunamadıysa karar, Robotistan'a e-posta (kamera + çek), kondansatör stoğu, Kerem'den PETG/diyot/adaptör bilgisi, 1.060 TL'lik sepet. Valf bekler.
2. **Daphnia kültürünü toparlamak** (beslemeyi kes, su yenile, ölüleri al, yedek kültür).
3. **Kerem: 4 numuneyi bas** (`coupon_*`), fotoğrafla; sonuca göre ölçü düzelt; sonra hücre + kelepçe.
4. Robotistan ve Royal Green cevapları → #50, #51 kararı.
5. Donanım gelince: kablolama (#11), fail-safe testi (#60), eşit ışıkta baseline (#52, rehber 06), mm/px (#53), 48 saat sızıntı (#56), temiz su ve kirletici testleri (#46, #47), demo videosu (#43).
5b. **1 Ara birleşmelerini karta yükle** (`scripts/deploy_board.py`): #69 (reset RPC'si yok, alarm kilidi), #67/#68 (akış sağlığı) kartta henüz yok; kart hâlâ eski sketch'i çalıştırıyor.
6. **Telegram botu (#59):** kullanıcı token'ı verip kurulumu benim yapmamı istedi (1 Aralık), henüz yapılmadı. `python scripts/telegram_setup.py` (token gizli girilir, ayarlar `~/.aquasentinel/telegram.json`, depoya girmez).
7. Panelde seçili aralıkta veri yoksa uyarı, KiCad şemasını güncelleme (KiCad kurulu olmalı), Project Hub yazısını yeni gerçeklere göre gözden geçirme (15–21 Aralık; düzeltilecek cümleler `docs/yarisma/iddialar.md` §4), resmî site adresi.

## 6. Riskler

- **Daphnia kültürü** (1 Aralık): su akvaryum gibi kokmaya başladı, büyük hayvanlar dipte ölü, sayı az (spirulina/maya fazla beslemesi şüphesi). Stresli hayvanlarla baseline alınmaz. Yeni kültür gerekebilir.
- **Çek kayıp ve sipariş gecikmesi:** takvimin en büyük riski.
- Hücre baskısı ve sızdırmazlık denenmedi; valf kararı yok (valf yoksa güvenlik iddiası sınırlı).
- Kirletici testleri için laboratuvar/öğretmen desteği belirsiz (OECD 202 karşılaştırması).

## 7. Bilgiler (gizli değil)

- Kart: `arduino@192.168.0.140` (ssh anahtarı), uygulama `~/ArduinoApps/aquasentinel`, konteyner `aquasentinel-main-1`, `data/config.json` kartta (deploy ayarları korur: eşik, polarity, kamera kaynağı, `learn_windows`, `mm_per_px`). Cihaz adı `lab-1`; cihaz sırrı bu bilgisayarda `~/.aquasentinel/`, depoda yok.
- Supabase proje `aqlsjwmlqecarfrqvooz`, tablo `team_members`, RPC `request_reset` (yalnızca isteği kaydeder; MCU'da karşılığı yok). Vercel: `aquasentinel-wulfas-projects.vercel.app`.
- Git yazarı bu bilgisayarda "Khan-Doruk". Kullanıcı WulfaW.

## 8. Açık sorular

Dorukhan'ın rolü · valf (Royal Green) · kamera ve çek (Robotistan) · resmî site adresi (`-jet` mi `-wulfas-projects` mı) · kirletici testleri nerede yapılacak.

## 9. Oturum devri (1 Aralık 2026)

Bulut (Claude Projects) oturumu bitti, local Claude Code'a geçildi. **Ayrıntılı devir: [`PROJECT_HANDOFF.md`](PROJECT_HANDOFF.md)** (merge edilen PR'lar #62–#71, #73–#75 ve commit'leri, testler, doğrulanmamışlar, görevler).

- **İlk iş:** yalnızca taslak PR #72'yi (Kerem üretim paketi, dal `claude/project-thread-ygspex` @ `9162c81`) güncel main'e göre tamamla; sonra 1 Ara birleşmelerini karta yükle.
- **Mekanik tasarım donduruldu.** Yeni parça/yeniden tasarım yok; yalnız ölçüme göre parametre güncellemesi ve üretim paketi.
- **Filament:** varsayılan PLA (hücre dahil); PETG yalnız PLA numunesi sızdırırsa (ChatGPT'nin PETG önerisi bütçe dışı, reddedildi).
- **Çalışma tercihleri:** token tasarrufu (paralel çok ajan açma), Ponytail kullan, Codex ile bağımsız denetim, mevcut tasarımları yeniden üretme, doğrulanmamışı kesin gibi sunma.
- **Supabase:** 1 Ara şema güncellemesi canlıda (doğrulandı). Kullanıcı: yeni kullanıcı kaydını kapatmayı doğrulamalı.
- **CUSUM:** mevcut eşiklerle tahmini ~1 yanlış alarm/gün [SİM]; eşik ≥ 48 sa temiz su kaydıyla belirlenecek. 28 Kas düşüşünün nedeni belirsiz (yalnız phototaxis değil); açık soru: 11:45–11:57 arası ne değişti.
- **#72 tamamlandı (1 Ara akşam, local):** `hardware/production/FINAL_PRINT_PACKAGE/` (+ zip) Kerem için hazır, her şey PLA (~570 g, 740 g payla). Codex denetimi: kutu vidası M3×20 → **M3×25**, tepsi köşe vidası M3×10 → **M3×12** (BOM #21 güncellendi, sepete eklenmeli). Ayrıntı: `PROJECT_HANDOFF.md` §16.
- **16 Ara:** D4184 modülü Robotistan'da tükendi → **LR7843**; tek `+` ucu, optokuplörlü sinyal, klemensler lehimlenecek; kartla denenmedi. KiCad şemasında ad hâlâ D4184 (aynı üç güç ağı).
- **16 Ara karar:** sipariş yalnızca Robotistan; kamera **ESP32-CAM OV5640** (tablet yedek). Robotistan'da 12 V adaptör yok: evden. Liste: `docs/ekip/siparis-sepeti.md`.
