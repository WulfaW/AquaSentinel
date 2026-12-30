# PROJECT_HANDOFF — AquaSentinel

> **Geçmiş belge (1 Aralık).** Güncel durum [`MEMORY.md`](MEMORY.md) içinde; yayın tarihi artık **17 Ocak 2027**.

Hazırlanma: **1 Aralık 2026**, Claude Projects bulut oturumundan local Claude Code oturumuna devir. Son tarih ve Project Hub yayını: **30 Aralık 2026**.
Bu dosya, bulut oturumunda (1 Aralık) yapılan her şeyin özetidir. Kalıcı kararlar ve gerekçeler [`MEMORY.md`](MEMORY.md), kısa kurallar [`CLAUDE.md`](CLAUDE.md) içindedir. **Bu dosyada token, şifre, anahtar veya secret yoktur, eklenmez.**

> Etiketler: **[YAZILIM]** testle doğrulandı · **[SİM]** simülasyon/geometri denetimi · **[KART]** gerçek kartta görüldü · **[FİZİKSEL]** gerçek donanımla doğrulandı. Bu oturumda **[FİZİKSEL] etiketli hiçbir şey yoktur.**

---

## 0. Local oturumun ilk görevi

1. `git pull` ile main'i al (bu dosyanın commit'i ve sonrası).
2. **Yalnızca PR #72'yi tamamla** (dal `claude/project-thread-ygspex`, son commit `9162c81`): bkz. §5. Yeni tasarım yok.
3. Ardından 1 Aralık birleşmelerini karta yükle: `python scripts/deploy_board.py --host 192.168.0.140` (kart hâlâ eski sketch'i çalıştırıyor; #69, #67/#68, #70 kartta yok).

## 1. Çalışma tercihleri (kullanıcı)

- Gereksiz token tüketme. Paralel çok sayıda ajan açma; bulut kredisi bu yüzden bitti.
- **Ponytail** kullan (en az kodla çalışan çözüm). **Codex** ile bağımsız denetim yap; ChatGPT/Codex bulgularını depodan doğrula, yanlışsa gerekçeyle reddet.
- Mevcut tasarımları gereksiz yere yeniden oluşturma. **Mekanik tasarım donduruldu (1 Ara):** sadece üretim paketi ve ölçüme göre parametre güncellemesi.
- Doğrulanmamış bilgiyi kesin gibi sunma; simülasyon, yazılım testi ve fiziksel testi karıştırma.
- Kendi yapabildiğin işi (merge, test, push) kullanıcıdan bekleme. Satın alma, ödeme ve hesap işlemleri kullanıcıdadır.
- Türkçe, samimi, net; teknik terimler İngilizce olabilir.

## 2. Amaç ve mimari (özet)

*Daphnia magna*'nın yüzme davranışını kamerayla izleyip su kalitesindeki bozulmayı erken uyaran, düşük maliyetli, güvenli bir yarışma prototipi (Arduino UNO Q, Robotistan Project Hub).

- **Linux (UNO Q MPU, `app/python/`):** kamera (tablet/DroidCam MJPEG, yedek ESP32-CAM) → `streamcam.py` arka plan okuyucu (kare geliş zamanı damgası, 5 sn timeout, artan aralıklı reconnect) → renk tabanlı tespit → izleme → 10 sn pencere metrikleri (+`mean_x`) → iki taraflı CUSUM (uyarı 4, alarm 7, öğrenme 180 pencere) → Supabase + (kurulmamış) Telegram.
- **Akış sağlığı (`streamhealth.py`):** < 5 FPS veya > 1 sn boşluk olan pencere yargılanmaz (NO_DATA); 30 sn sürerse izleme kaybı → heartbeat durur → valf kapanır. Tekrar eden kareler atlanır. Olaylar: `STREAM_UNUSABLE`, `STREAM_OK`.
- **MCU (STM32, `app/sketch/`):** açılışta FAILSAFE; heartbeat 6 sn; pompa yalnızca NORMAL'de; ALARM ve FAILSAFE'te pompa+valf kapalı; **valfi yalnızca cihazdaki düğme açar**; alarm kilidi FAILSAFE boyunca korunur; `request_reset` Bridge fonksiyonu yok. **Donanım watchdog'u yok** (UNO Q sketch'i için resmî API yok); son çare ana şalter + sigorta.
- **Dashboard:** Next.js + Supabase, Vercel'de canlı. Panel reset isteği yalnızca kaydedilir; valf açmaz.
- **Elektrik:** 12 V 3 A → 3 A sigorta → kart VIN (hep açık) + ana şalter (yalnızca pompa/valf hattı, +12V_SW) → 3× AOD4184A modül (valf D5, pompa D6, yedek), 1N4007, 100 nF, 1000 µF; buzzer BC337 (D7), buton D4, DS18B20 D2. Pompa PWM'siz aç/kapa.

## 3. Bu oturumda birleşen PR'lar (main)

| PR | Merge commit | Konu | İçerik |
|---|---|---|---|
| #62 | `2d09138` | Dashboard/Supabase | Secret taraması temiz (134 commit), mükerrer parti kaydı engeli, `received_at`, realtime kopunca aralık yeniden yükleme, Sourcery düzeltmeleri |
| #63 | `85419cd` | Dashboard | Sunum modu (`/dashboard?demo`), demo verisi yalnız tarayıcıda |
| #64 | `1ff1b6d` | Dokümantasyon | `docs/yarisma/` (iddialar, bilimsel yöntem, fiziksel doğrulama, 48 sa formu, risk matrisi+FMEA, jüri S&C, takvim), mimari/README/MEMORY güncellemesi |
| #65 | `7334bae` | Elektronik | BOM/kablolama/KiCad v2 tutarlı (ERC 0 hata), PWM kalıntıları silindi, `docs/ekip/09-elektronik-montaj.md` (E1–E10 ölçüm formu) |
| #66 | `3711b1c` | Mekanik | Hücre v2 denetimi (`audit_v2.py`), 76×26 lam seçeneği (`stl/v2/slide_76x26/`), `coupon_frame_fit` somun yuvası düzeltmesi, yeni kamera tutucu (22–155 mm) |
| #67 | `58dc68c` | Kamera akışı | `streamcam.py`, `streamhealth.py`, `vision/stream_probe.py` (FPS/gecikme ölçümü) |
| #68 | `f5d3805` | CV/CUSUM | Tekrar kare atlama, boşlukta iz sıfırlama, seyrek ama taze karede valfin açık kalması açığı kapatıldı, `mean_x`, FPS'ten bağımsız hız (varsayılan kapalı). Eşikler değişmedi |
| #69 | `4912691` | MCU güvenliği | `request_reset` kaldırıldı, alarm kilidi FAILSAFE boyunca, MCU restart sonrası alarm yeniden gönderme, `docs/mcu-fault-injection-plan.md` (T1–T13) |
| #70 | `52d1207` | Kamera akışı | Sourcery bulguları: kopma/donma süreleri kare geliş zamanından, FPS fazla hesaplama, config doğrulama, backoff |
| #71 | `d911381` | Dashboard | `STREAM_*` olayları kamera filtresinde |
| #74 | `4b0bdc0` | Mekanik Konu 1 | `hardware/parts/` 29 STL, parametrik `parts.py`, `PARCALAR.md`, `interfaces.json`; kamera tutucu `stop_h` 5→4 |
| #75 | `5b2eca3` | Mekanik Konu 2 | Elektronik kutusu v2 (`hardware/enclosure/`), bütünleşik cihaz (`hardware/assembly/`: GLB, patlatılmış GLB, `parts.json`, renderlar, teknik resimler), 680 entegrasyon kontrolü |
| #73 | `8b31819` | Mekanik Konu 3 | `hardware/audit/mech_audit.py` (`--strict`, `--assembly`), `docs/mekanik-dogrulama.md`; CI 60 STL + cihaz GLB'yi her PR'da denetliyor |

## 4. Açık / taslak PR'lar

- **#72 — Kerem üretim paketi (TASLAK, merge edilmedi).** Dal `claude/project-thread-ygspex` @ `9162c81`. Kredi bitince durduruldu.

## 5. #72'de yarım kalanlar

> **Güncelleme (1 Ara, local oturum):** bu maddelerin hepsi tamamlandı, bkz. §16.

Var: `hardware/production/parts.py` (parça kaydı), `build_package.py`, `render3d.py`; P01–P12 (hücre v2, kelepçeler, 4 numune, kamera tutucu, eski kutu) için baskı tablosu + CSV, teknik çizim PDF'i, montajlı/patlatılmış görünümler, 10 adımlı montaj rehberi, numune düzeltme rehberi, filament hesabı (eski kapsam: ~124 g cihaz + 133 g kutu).

Eksik:
1. Güncel main ile birleştirme (#73–#75 sonrası).
2. P13–P44: `hardware/parts/` 29 parça + kutu v2 + `tray_corner` kayda eklenmeli; çizimleri ve PDF yeniden üretilmeli.
3. Konu 2'nin GLB'si ve renderları görünümlere bağlanmalı; parça durumları `mech_audit` + `PARCALAR.md` ölçüm listesinden alınmalı.
4. Tek ölçüm formu (bkz. §8). BOM #21 vida/somun sayısı paketle eşitlenmeli (BOM 8 vida, somun yok; ilk kapsamda bile 13 vida + 5 somun gerekiyor; yeni parçalarla artar).
5. Varsayılan filament **PLA** (elde PETG yok); PETG yalnız "PLA numunesi sızdırırsa" alternatifi. Toplam filament yeniden hesaplanmalı (`PARCALAR.md` dolu üst sınır 632 g PLA; 3 duvar + %20 dolguyla gerçek tüketim ~%60–80'i).
6. Önerilen klasör: `FINAL_PRINT_PACKAGE/01_PRINT_NOW, 02_PRINT_AFTER_COUPON_TESTS, 03_PRINT_AFTER_MEASUREMENTS, 04_ASSEMBLY_GUIDE, 05_TECHNICAL_DRAWINGS, 06_FULL_DEVICE_MODEL, 07_MEASUREMENT_FORM`.
7. Testler + `mech_audit --strict` + CI.

## 6. Mekanik tasarım ve baskı sırası

Kaynaklar (düzenlenebilir olan Python betikleridir, STEP yok): `hardware/flow-cell/flow_cell.py`, `hardware/camera-holder/camera_holder.py`, `hardware/parts/parts.py`, `hardware/enclosure/enclosure.py`, `hardware/assembly/assembly.py`, `hardware/audit/mech_audit.py`.

**Aşama 1 — hemen (PLA, birer adet):** `coupon_frame_fit`, `coupon_ear`, `coupon_barb`, `coupon_mesh_slot` (`hardware/flow-cell/stl/v2/`). Baskı öncesi eldeki lam kumpasla ölçülmeli (75×25 mı 76×26 mı).
**Aşama 2 — numuneler geçince:** 4 mm hücre + **3 mm kelepçe** (önce bu kombinasyon), kamera tutucu (taban/kolon/kızak), ölçek referansı, hortum klipsleri. `PARCALAR.md`'de `numune-basilabilir` olanlar (valf tabanı, tablet ayakları foot/spacer, LED köşe, difüzör çerçevesi, kabin köşe/kenar/ayak, ölçek hedefi) birer adet deneme basılabilir.
**Aşama 3 — ölçüm sonrası (`olcum-bekliyor`):** pompa beşiği + ped yuvası, valf adaptörleri, kenar klipsi, kap yuvaları, kapak/prob geçişleri, prob klipsi, ESP32-CAM adaptörü, tablet üst ayak ve durdurucu, kabin hortum geçişi, alternatif hücre, elektronik kutusu v2 (KCD4, jak, modül, buton ölçüleri), marka plakası.
**Aşama 4 — hazır alınacak/kesilecek:** 740×400×5 mm taban (Forex/kontrplak), ~470×350×45 mm iç ölçülü tepsi, mat siyah kabin levhaları, kauçuk pedler, M3 vida/somun/pul.

**Bilinen riskler [SİM]:** hortum dikeni duvarı 0,7 mm (yana ~10 N kırar, hortumu düz it); kanal üstü 0,66 mm (3 katman, kuru delik testi); 0,8 mm conta: 81 tolerans kombinasyonunun 6'sında < %10 sıkışma (kordonu `coupon_frame_fit` ölçümüne göre seç); 2 mm kelepçe 0,04–0,22 mm esneme tahmini (varsayımsal kuvvet), 3 mm ~%40 az; PLA'da 48 sa sonra vida gevşemesi kontrolü.

## 7. Bütünleşik cihaz

Taban 740×400×5 mm hazır levha; tepsi iç ölçü yer tutucu 470×350×45 mm (ışık kabini 314×224 mm yer kaplıyor; daha küçük tepsi bulunursa `Layout` küçültülür, kontroller söyler). Elektronik kutusu tepsinin dışında, 25 mm boşluk, 12 mm ayak, kablo çentikleri tepsiye bakan duvarda, 12 V jak arkada, marka plakası önde. Pompa tepside 25 mm yükseltili ped yuvasında kauçuk pedler üzerinde, kameradan ≥ 20 mm uzak, kabin dışında. Kaplar önde, yukarı çekilip çıkar. Hortumlar kabine arka 46×20 mm çentikten girer. Islak/kuru ayrımı, çakışma, çıkarılabilirlik, pompa-kamera mesafesi, hortum/kablo güzergâhı her derlemede kontrol ediliyor [SİM]. Pompa, valf, kaplar, LED panel, ESP32-CAM gövdeleri zarf (ölçülmedi).

## 8. Gerekli fiziksel ölçümler (mm)

Tepsi iç en×boy×yükseklik · lam en×boy×kalınlık · A5 LED panel en×boy×kalınlık · pompa (Kamoer NKP-DC-S10) motor çapı, uzunluk, kafa ölçüleri · valf gövdesi ve bağlantı çapları · numune ve atık kabı taban çapı, yükseklik, kapak kalınlığı · kamera kartı ve lens, lens açısı, en yakın net mesafe · tablet en×boy×kalınlık · KCD4 kesiti, 12 V jak, MOSFET modülü, buton · `coupon_frame_fit` cep ve oluk derinliği · kelepçede sentil testi · taban levhası kalınlığı. Ayrıntılı liste: `hardware/parts/PARCALAR.md` (M01–M21), `docs/ekip/09-elektronik-montaj.md` (E1–E10).

## 9. BOM, satın alma, bütçe

`hardware/bom.md` v3, `docs/ekip/siparis-sepeti.md`. Robotistan sepeti ≈ **1.060,21 TL**, **sipariş verilmedi**; en geç **5–6 Aralık**. Hediye çeki (~50 USD) kayıp. Kamera kiti (ESP32-CAM OV5640 1.012,03 TL + FTDI 99,41 TL) ve valf (Royal Green 2.150 TL) beklemede. PETG (743,79 TL) yalnız çek kalırsa / PLA başarısız olursa. Filament için şu an ek alım gerekmiyor (hesap #72'de kesinleşecek).

**Reddedilenler ve nedeni:** pilot/diyafram valf (0 bar'da açılmaz) · pirinç valf 2W-025-08 (bakır Daphnia'ya zehirli) · kendi pinch valfimiz (denenmemiş) · ayrı E-stop (ana şalter yeter) · sızıntı sensörü · pompa için hızlı/Schottky diyot (PWM yok, 1N4007 yeter) · 1N5822, ESP32-CAM-MB, basınç tahliye T'si, NTC yedek · LM2596 (5 V USB adaptör var) · UNO Q için uydurma watchdog API'si · "alarm koşulu giderilmeden reset olmasın" kuralını sensörle uygulamak (valf kapalıyken suyun temizlendiğini sensör göremez; karar yerindeki düğmede) · 1 mm conta kordonu (%50 ezilir) · büyük taban/tepsiyi 3B basmak · STEP çıktısı (mesh tabanlı, düzenlenemez).

## 10. Supabase

Uygulandı ve salt okunur sorguyla doğrulandı (1 Ara): `received_at` sütunu, iki kopya engeli indeksi, yeni `ingest()`. RLS ve yetkiler repoyla aynı; secret yok.
**Kullanıcının yapacağı:** Supabase → aquasentinel → Authentication → Sign In / Providers → **"Allow new users to sign up" kapalı** olmalı (reset yetkisi e-postaya bağlı). Yapıldıysa doğrulanmadı; SQL ile görülemiyor.

## 11. Testler (1 Ara)

[YAZILIM] Firmware: 32 test, 2641 kontrol, 0 hata · Python: 117–118 test (sürüme göre), `vision/tests` 104/104 · Dashboard typecheck/build · KiCad ERC 0 hata/0 uyarı · Secret scan temiz · `mech_audit --strict`: 60 STL + cihaz GLB, 0 bloklayıcı · `assembly.py`: 680 entegrasyon kontrolü. CI'da tümü yeşil (#73 merge'ünde 6 iş).
[KART] 28 Kas: ~2 saat kayıt; MCU hep FAILSAFE (aktüatör yok), sıcaklık yok. Sayı 33→21 (11:45'te yeniden başlatma), ikinci oturumda sayı sabitken hız ve aktif oran düştü; Run 2'de 19→10. **Neden belirsiz:** phototaxis, ısınma, oksijen, kültür sağlığı, kamera otomatik pozlama elenemiyor. Ön deneme sayılmalı, baseline değil. Açık soru: 11:45–11:57 arasında düzenekte ne değişti?
[SİM] CUSUM: bağımsız pencerede günde ~2 uyarı, yılda ~1–4 alarm; 28 Kas korelasyonuyla (~0,3) **günde ~1 yanlış alarm**. Eşik ancak ≥ 48 sa temiz su kaydıyla belirlenir.

## 12. Fiziksel olarak doğrulanmamışlar (hepsi)

Kartta 1 Ara kodları (yüklenmedi) · fail-safe/alarm kilidi/düğme davranışı (T1–T13) · MOSFET AOD4184A'nın 3,3 V kapıyla iletimi (R_DS(on) yalnız ≥ 4,5 V'ta tanımlı) · pompa akımı (0,42 A satıcı değeri), 12 V düşüşü, modül ısınması · MCU açılışında LED matrix'in Bridge'den önce başlatılmasının etkisi (datasheet uyarısı) · hücre sızdırmazlığı, 48 sa testi · tüm baskılar (hiçbiri basılmadı) · lam ölçüsü · mm/px (0,25 tahmin) · kamera FPS/gecikme (`stream_probe.py` ile ölçülecek) · eşit ışıkta baseline · kirletici testleri · valf ve kamera seçimi · Telegram · ESP32-CAM.

## 13. Bağımsız incelemeler

- **Kabul edilen:** üst camı sökülebilir yapma, mesh/kordon/kulak düzeltmeleri, M-M jumper, 100 nF, makaron, yedek BC337/sigorta/buzzer, ana şalteri aktüatör hattına alma, 4 mm hücre + 3 mm kelepçe önceliği, aşamalı baskı sırası, büyük tepsiyi hazır alma, yarım işi Codex'e tamamlatma.
- **Reddedilen/düzeltilen:** pompa için hızlı diyot, sızıntı sensörü, ayrı E-stop · ChatGPT (1 Ara): "#73 taslak" yanlış (merge edildi, `8b31819`); "nihai hücre/kelepçe/pompa/valf/klips PETG" → elde PETG yok, bütçe dışı; varsayılan PLA.
- Sourcery: #62'de 10 bulgu (9 düzeltildi, 1 gerekçeyle red), #64'te 15 (hepsi), #67'de 11 (6 gerçek, #70'te düzeltildi), #68'de 1 güvenlik bulgusu (düzeltildi). Sourcery'nin haftalık ücretsiz hakkı doldu.

## 14. Görevler

**WulfaW:** siparişi en geç 5–6 Ara ver · Supabase kayıt kapatmayı doğrula · 28 Kas 11:45–11:57 sorusunu cevapla · ölçüleri al (§8) · kart gelince deploy + fail-safe testi (#60) · Royal Green ve Robotistan cevapları (#50, #51) · Telegram (#59).
**Kerem:** lamı ölç, Aşama 1 numunelerini PLA ile bas ve fotoğrafla · Daphnia kültürünü toparla (beslemeyi azalt, su yenile, ölüleri al, yedek kültür) · hediye çeki için Robotistan'a yaz · numuneler geçince 4 mm hücre + 3 mm kelepçe · 48 sa sızıntı testi (#56).

## 15. 30 Aralık'a kadar

Takvim: `docs/yarisma/takvim.md` (sipariş 5–6 Ara, feature freeze 14 Ara, yayın öncesi kapı 29 Ara, B planı). Kritik yol: sipariş → parça → montaj → fail-safe testi → eşit ışıkta ≥ 48 sa temiz su baseline → eşik kararı → kirletici testi (öğretmen/lab onayıyla) → demo videosu → Project Hub yazısı (`docs/yarisma/iddialar.md` §4'teki cümleler düzeltilerek).

## 16. Local oturum, 1 Aralık akşamı: #72 tamamlandı

Dal `claude/project-thread-ygspex` main ile birleştirildi (#73–#75 zaten içindeydi: kayıt 45 parça, P01–P44 + X01). Yapılanlar:
- **PLA kararı uygulandı:** kayıttaki bütün malzemeler PLA, filament tablosu tek sütun. Toplam ≈ **570 g PLA**, %30 yeniden baskı payıyla ≈ 740 g (1 kg makaranın altında, satın alma yok). PETG yalnız PLA hücre sızdırırsa / kutu 45 °C'yi geçerse, onayla.
- **`hardware/production/FINAL_PRINT_PACKAGE/` + zip** (`build_package.py --final`; `--check` STL'lerin kaynağıyla aynı olduğunu CI'da doğrular): 01 şimdi bas (4 numune), 02 numuneler geçince, 03 ölçüm sonrası (ölçüm bekleyen parçalar ayrı), 04 montaj rehberi, 05 teknik çizimler, 06 tam cihaz GLB, 07 tek ölçüm formu (MD + CSV).
- **Windows hataları:** `build_package.py` kayıtsız STL listesi `\` yüzünden hepsini kayıtsız sanıyordu (düzeltildi, `as_posix`); `mech_audit.py` Windows'ta cp1254 ile çöküyordu (stdout utf-8).
- **Codex bağımsız denetimi (gpt-6.2-sol, salt okunur), depodan doğrulanan bulgular:**
  - **M3 × 20 kutu vidası kısa:** kulak 4 + ayak 12 + levha 5 = 21 mm (pul + somun ile ≈ 24). **M3 × 25** oldu (H13, BOM #21, rehberler).
  - **Tepsi köşe tutucusu M3 × 10:** 3 mm flanş + 5 mm levha ile somunda yalnız ~2 mm diş. **M3 × 12** oldu (12 adet); BOM #21 vida dökümü: 8 × M3×8, 10 × M3×10, 12 × M3×12, 4 × M3×6–8 (UNO Q), 4 × M3×25 = 38 (toplam değişmedi), 30 somun, 4 pul.
  - P01 kabul ölçütü henüz basılmamış P06'yı gerektiriyordu (düzeltildi); 76×26 varyantlarının CSV ölçüleri ilk dosyadan kopyalanıyordu (varyant başına hesaplanıyor); ölçüm formunda tepsi, taban levhası kalınlığı, basılmış P05 ölçüsü ve kutu ölçüleri eksikti (eklendi); P19/P20 vida boyu, P23 bant ve P36 bant tutarsızlıkları; "camı ezemez", "sıçramaya dayanıklıdır", "kırılmaz" gibi denenmemiş iddialar yumuşatıldı.
  - **Kabul edilmedi/not:** paketin PETG'ye dönüş cümlesi kasıtlı (yalnız şartlı yedek).
- [YAZILIM] pytest 123/123, pyflakes temiz, `mech_audit --strict` 0 bloklayıcı, `build_package.py --check` yeşil. **[FİZİKSEL] hiçbir şey yok.**
- **Satın alma notu:** BOM'da vida satırı güncellendi (M3 × 25 × 4, M3 × 12 × 12). Sipariş henüz verilmediği için sepete eklenmeli.

