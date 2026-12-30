# Görüntü işleme ve CUSUM: bilimsel denetim (1 Aralık 2026)

Kapsam: `app/python/aquasentinel/` içindeki `detect.py`, `track.py`, `metrics.py`, `pipeline.py`, `anomaly.py` ve 28 Kasım 2026 kart kayıtları (`data/raw/2026-11-28_board_run*.csv`, git dışında). Bu belge **yazılım ve sentetik veri** üzerine kuruludur; gerçek Daphnia ile doğrulanmış bir şey içermez. Her bulgunun yanında türü yazıyor:

- **[KOD]** kodu okuyarak bulundu,
- **[SENTETİK]** sentetik veriyle ölçüldü (`vision/tests/test_science.py`, `vision/cusum_study.py`),
- **[KAYIT]** 28 Kasım kaydından hesaplandı (`vision/run_trends.py`),
- **[HİPOTEZ]** veriyle tutarlı ama kanıtlanmamış,
- **[FİZİKSEL]** gerçek kamera/hayvan/hücre ile test edilmesi gereken.

Eşikler (`k = 1`, uyarı 4, alarm 7, öğrenme 180 pencere, `threshold 18`, alan 20–600 px, `active_threshold`) **değiştirilmedi**.

---

## 1. Özet

1. **28 Kasım düşüşünün tek açıklaması phototaxis değil.** Run 1'in ikinci oturumunda (11:57–12:57) görülen hayvan sayısı sabitken (~20–24) hız ve aktif oran son 20 dakikada düştü; yani bu bölümde düşüş "hayvanlar görüş alanından çıktı" ile açıklanamaz. Run 2'de (12:57–13:30) sayı 19'dan 10'a indi, ama hızdaki düşüş sayı hesaba katıldıktan sonra da sürüyor (yaklaşık −0,18 mm/s / 10 dk). Kayıtta x konumu, sıcaklık, ışık ve kamera pozlaması yok; bu yüzden neden belirlenemiyor. Ayrıntı: bölüm 3.
2. **CUSUM yorumundaki "yılda birden çok daha az yanlış alarm" iddiası yanlıştı.** Bilinen baseline ve bağımsız pencerelerde bile 4 tek taraflı toplamın en büyüğüyle alarm (h = 7) yılda yaklaşık 1–4 kez, uyarı (h = 4) **günde ~2** kez. Pencereler arası korelasyon (28 Kasım'da gecikme-1 korelasyonu 0,2–0,5) bunu çok büyütüyor: φ = 0,3'te günde ~1 alarm, φ = 0,5'te ~9. Kod yorumu düzeltildi; eşikler değişmedi. Gerçek eşik ancak ≥ 48 saatlik temiz su kaydından `vision/baseline_report.py` ile seçilebilir. Bölüm 4.
3. **Donmuş/tekrarlanan kareler sahte hareketsizlik üretiyordu.** Aynı resim tekrar gelince her hayvan o kare için hız 0 alıyordu, yani "hareketsizlik" kirlilik sinyaline benziyordu; donma bitince de izler kopuyordu. Artık tekrar eden kare boru hattına girmiyor. Bölüm 5.1.
4. **Kamera takıldığında (kareler arası > 1 s) izler sıfırlanıyor**, boşluk pencerede `max_gap_s` olarak raporlanıyor, sıralaması bozuk zaman damgaları yok sayılıyor. Seyrek kareli pencerenin yargılanmaması tek yerde, PR #67'nin `streamhealth.py` + `main.py` kuralında (< 5 FPS ya da > 1 s boşluk); dedektöre ayrı bir kopya eklenmedi. Bölüm 5.2.
5. **Kare-kare hız ölçümü FPS'e bağımlı olabilir.** Merkez noktası titremesi 0,3 px olsa 15 FPS'te hız ~%9, 30 FPS'te ~%30 fazla çıkıyor [SENTETİK]. Kartta FPS 9–17,5 arasında oynadı. Gerçek titreme bilinmiyor. İsteğe bağlı "kiriş hızı" (`speed_interval_s`) eklendi, **varsayılanı kapalı**: gerçek kayıtla karşılaştırılmadan açılmamalı. Bölüm 5.3.
6. **Pencere çıktısına** `n_frames`, `max_gap_s` ve `mean_x` eklendi (CSV'ye yazılması Konu 5 / `main.py` işi). `mean_x` olmadan yan ışığa göç (phototaxis) hipotezi veriyle test edilemez.

Test sonucu: bölüm 7.

---

## 2. Ölçüm zinciri: ne ölçülüyor, nerede yanılabilir

### 2.1 Tespit (`detect.py`) [KOD]

- Kartta `polarity = "color"`: (kırmızı − mavi) − 45×45 kutu ortalaması > 18 ise piksel hayvan. Arka plan görüntüsü kullanılmıyor.
- **Pozlama ve beyaz dengesine duyarlı.** Kırmızı−mavi farkı kameranın otomatik beyaz dengesi ve pozlaması değiştikçe değişir; aynı hayvan eşiğin üstüne veya altına düşebilir. Tablet/DroidCam otomatik modda kalırsa, ışık değişimi **sayıyı** değiştirir (hayvan davranışı değişmeden). [FİZİKSEL: beyaz dengesi ve pozlama kilitli/serbest iki kayıt.]
- **Kalabalık ve üst üste binme.** İki hayvan değince tek kontur olur; alan 600 px'i geçerse tamamen atılır, geçmezse tek hayvan sayılır ve merkezi ikisinin ortasına kayar. Sonuç: yoğun bölgelerde sayı düşer, hız örneği kaybolur. Hücre derinliği 4–5 mm olduğundan dikey üst üste binme de olur. Sayı metriği (`n_detected`) bu yüzden yoğunlukla doğrusal değildir.
- 45×45 yerel ortalama, birbirine yakın birkaç turuncu hayvanda ortalamayı yükseltir ve kontrastı düşürür: kümelenmiş hayvanlar yalnız hayvanlardan daha zor görülür.
- Odak dışı (hücre derinliğinde yukarı/aşağı giden) hayvan bulanıklaşır, kroma farkı azalır, kaybolabilir. Daphnia'nın dikey göçü sayı düşüşü gibi görünebilir.

### 2.2 İzleme (`track.py`) [KOD]

- Açgözlü en yakın komşu, kapı = `max_speed × Δt` (Δt zaman damgasından; kare numarasından değil, bu doğru).
- 28 Kasım'da `n_tracks / n_detected` = 1,17–1,29: her pencerede hayvanlardan %17–29 fazla iz var, yani izler kopuyor ve yeniden başlıyor (çarpışma, kısa kayıp, görüş alanına girip çıkma). [KAYIT]
- Bir iz ancak penceredeki karelerin ≥ ¼'ünde hız örneği verirse sayılıyor (15 FPS × 10 s'de ≥ 37 örnek ≈ 2,5 s). **Seçim yanlılığı:** görüş alanından hızla geçen hızlı hayvanlar daha kısa iz bırakır ve dışarıda kalabilir; kenarda veya dipte duran yavaş hayvanlar hep sayılır. Ortalama hız bu yüzden aşağı yanlı olabilir ve bu yanlılık hayvanların dağılımı değişince değişir.
- Kimlik değişimi (iki hayvan kesişince izlerin yer değiştirmesi) nüfus ortalamalarını az etkiler; bu kabul edilebilir.

### 2.3 Metrikler (`metrics.py`) [KOD]

- `speed`: izlerin kendi ortalama hızlarının medyanı. `active_fraction`: ortalama hızı `active_threshold`'u (1 mm/s) geçen izlerin oranı.
- **`active_fraction` ölçeğe bağlı:** eşik mm/s cinsinden, ama `mm_per_px = 0,25` bir tahmin (#53). Ölçek 1,5× yanlışsa eşik de 1,5× yanlış. Dedektörün z-skoru hız için ölçekten bağımsızdır (oran), aktif oran için değildir. Kalibrasyondan önce mutlak mm/s değerleri ve "aktif" tanımı **raporlanmamalı**.
- `mean_y` görüntünün dikey ekseni; kamera yukarıdan bakıyorsa bu su derinliği değil, yatay düzlemde bir eksen. **x konumu yoktu**, yan ışığa doğru kayma ancak lambanın hangi eksende olduğuna göre `mean_y`'de görünürdü. `mean_x` eklendi.
- `active_fraction` bir oran olduğu için gürültüsü hayvan sayısıyla değişir: ~20 iz ve p ≈ 0,75'te binom SS ≈ 0,10; 28 Kasım'daki SS 0,09–0,12 bununla uyumlu [KAYIT]. Sayı 10'a düşünce aynı oran ~%40 daha gürültülü olur; dedektör sabit baseline yayılımı kullandığı için **az hayvanla yanlış alarm olasılığı artar**.

### 2.4 Dedektör (`anomaly.py`) [KOD]

- Medyan ve MAD (×1,4826) ile sağlam z; iki taraflı CUSUM, k = 1; en büyük toplam ≥ 4 uyarı, ≥ 7 alarm, alarm kilitlenir.
- Yayılım tabanı: medyanın %5'i, aktif oran için 0,05. 28 Kasım'da gerçek MAD-σ (hız 0,46–0,69) tabanın üstündeydi, taban devreye girmedi [KAYIT].
- Baseline yalnız sakin NORMAL pencerelerde güncelleniyor (skor < 2). Bu, yavaş toksik etkiyi yutmayı önler; ama baseline'ın kendisi trendliyse (28 Kasım'daki gibi) dedektör trendin devamını doğru olarak "değişim" diye işaretler. Bu bir hata değil, **baseline'ın durağan olmaması** sorunudur.
- Kare kapsamı kötü pencereler dedektöre hiç gelmez: `main.py` bunları `streamhealth.py` ile eler (PR #67, bölüm 5.2).

---

## 3. 28 Kasım kayıtları [KAYIT]

Komut: `python vision/run_trends.py data/raw/2026-11-28_board_run1_colour_1130-1256.csv data/raw/2026-11-28_board_run2_colour_1257-1330.csv --learn 180`

Run 1 dosyası aslında **iki oturum** (11:45:29'da t_end_s sıfırlanıyor, 11:56:58'de yeniden başlıyor, arada ~11 dk kayıt yok). Hız mm/s, `mm_per_px = 0,25` tahminine göre (mutlak değer güvenilmez, göreli değişim anlamlı). Sıcaklık hiç kaydedilmemiş (sensör bağlı değildi), MCU hep FAILSAFE (donanım yok).

| Oturum | Saat | Pencere | Sayı (medyan) | Hız | Aktif oran | mean_y | FPS |
|---|---|---|---|---|---|---|---|
| 1a | 11:30–11:45 | 91 | 31 → 33 | 6,25 → 6,09 | 0,84 → 0,81 | 0,75 → 0,71 | 14,7–14,9 |
| 1b | 11:57–12:57 | 357 | 21 → 20 | 5,50 → 4,69 | 0,78 → 0,64 | 0,70 → 0,64 | 15,0–15,4 |
| 2 | 12:57–13:30 | 195 | 19 → 10 | 5,15 → 3,99 | 0,71 → 0,46 | 0,59 → 0,60 | 15,5–16,1 |

(Her hücre ilk ve son 10 dakikanın medyanı.)

| Oturum | Hız trendi / 10 dk | Sayıyı hesaba katınca hız trendi | Sayı trendi / 10 dk | Gecikme-1 korelasyon (trendsiz): sayı / hız / aktif |
|---|---|---|---|---|
| 1a | +0,08 | +0,02 | +2,9 | 0,51 / 0,09 / 0,17 |
| 1b | −0,12 | −0,12 | −0,06 | 0,85 / 0,30 / 0,44 |
| 2 | −0,30 | −0,18 | −2,4 | 0,77 / 0,18 / 0,16 |

Gözlemler:

1. **Oturum geçişlerinde basamak var:** 11:45'te 33 hayvan, 11:57'de 21; Run 2 19 ile başlıyor. Yeniden başlatmalar arasında düzenekte bir şey değişmiş olabilir (kamera, ışık, kap, ayar). Neyin değiştiği kayıtta yok. **Soru:** 11:45–11:57 arasında ne yapıldı?
2. **1b'de sayı sabitken hız ve aktiflik düştü** (12:37'den sonra). Bu bölümde "hayvanlar görüş alanından çıktı" açıklaması tek başına yetmez.
3. **Run 2'de sayı belirgin düştü**, hız da düştü; hız düşüşünün yaklaşık üçte biri pencere düzeyinde sayıyla birlikte değişiyor (hız ≈ +0,05 mm/s / hayvan), kalan kısım sayıdan bağımsız.
4. **FPS yükseldi** (hayvan azaldıkça işlem hafifledi; sayı ile FPS korelasyonu −0,4 / −0,55). Kare-kare yöntemde FPS artışı hızı **yukarı** iter (bölüm 5.3); yani hız düşüşü FPS'ten kaynaklanmıyor, varsa FPS etkisi düşüşü biraz gizliyor.
5. **Dedektör tekrar oynatımı kartla birebir aynı:** Run 2 180 pencere öğrenip 192. pencerede `active_fraction down` ile alarm (skor 7,6), kart da aynısını kaydetmişti. Bu, replay aracının kartla aynı hesabı yaptığını doğruluyor. 1b'de 30 pencerelik öğrenmeyle 48. pencerede `speed up` alarmı vardı; 180 pencereyle olsaydı alarm 258. pencerede `active_fraction down` olurdu (12:40 civarı).

### 3.1 Olası nedenler (hepsi [HİPOTEZ])

| Neden | Lehte | Aleyhte / eksik | Nasıl ayırt edilir |
|---|---|---|---|
| Phototaxis (yan ışığa göç) | Run 2'de sayı düşüşü; ekip ışığın yandan geldiğini gözlemledi | 1b'de sayı sabitken hız düştü; `mean_y` Run 2'de sabit; x kaydı yok | Eşit, yönsüz ışık + `mean_x`/`mean_y` kaydı; lamba yönünü değiştirip göçün yönü değişiyor mu |
| Isınma (lamba, tablet, oda) | Kapalı, küçük hacimde saatlerce ışık | Sıcaklık kaydı yok; ısınma genelde hızı **artırır** (Q10 > 1), sadece çok yüksek sıcaklıkta düşürür | DS18B20 ile kayıt; ışığı kapalı tutup sıcaklık sabitken tekrar |
| Oksijen azalması / CO₂, amonyak birikimi | 30+ hayvan, küçük kap, akış yok, saatlerce | Hacim ve hayvan yoğunluğu bilinmiyor | Çözünmüş O₂ ölçümü yoksa: aynı hayvanlarla geniş kap ve küçük kap karşılaştırması; havalandırılmış kontrol |
| Kültür sağlığı / açlık | 1 Aralık'ta kültürde ölüm ve koku bildirildi | 28 Kasım'daki durumu bilinmiyor | Deney öncesi sağlık kriterleri (bölüm 3 protokol) |
| Alışma / kullanım stresi | Hayvan aktarıldıktan sonra ilk dakikalarda yüksek aktivite tipik | 1a'da düşüş yok | Aktarmadan sonra ≥ 30 dk alışma; ilk 30 dk analiz dışı |
| Günlük ritim | Saat 11:30–13:30 | Tek gün, kontrol yok | Aynı saatlerde birden çok gün |
| Kamera otomatik pozlama / beyaz dengesi | Renk modu kromaya dayanıyor; sayı oturum başında basamaklı değişti | Kare parlaklığı kaydedilmedi | Kare başına ortalama parlaklık ve kroma kaydı; pozlama kilitli kayıt |
| Takip kaybı / dikey göç | Hayvanlar dibe çökerse veya yüzeye çıkarsa odak dışı | Derinlik bilinmiyor | Hücre derinliğini 4–5 mm'ye düşürmek (v2 hücre); yandan kontrol videosu |
| Ölüm / hareketsizlik | Dipte ölü hayvan bildirildi (1 Ara) | Hareketsiz hayvanlar sayılmaya devam etmeli, sayı düşmemeli (renk modu) | Deney sonunda canlı/ölü sayımı |

Sonuç: Mevcut veriyle phototaxis **olası nedenlerden biri**; özellikle 1b'deki "sayı sabit, hız düşüyor" deseni başka bir etken (ısı, oksijen, kültür sağlığı, alışma) olduğunu düşündürüyor. Kayıt bilimsel baseline olarak **kullanılmamalı**: süre kısa, düzenek oturumlar arasında değişmiş, sıcaklık yok, hücre yok, ışık yönlü.

---

## 4. CUSUM'un istatistiksel davranışı [SENTETİK]

Komut: `python vision/cusum_study.py --out docs/bilim/cusum-calismasi.md` (tam tablolar orada). Pencere 10 s, 8640 pencere = 1 gün.

**4.1 Bilinen baseline (z tam doğru), yanlış alarm/uyarı sayısı.** φ: bir pencerenin bir sonrakiyle korelasyonu (AR(1)); ρ: hız ile aktif oran arası korelasyon (28 Kasım'da 0,6–0,8).

| φ | uyarı (h = 4) / gün | alarm (h = 7) / gün |
|---|---|---|
| 0 | ~2 | ~0,003–0,01 (yılda ~1–4) |
| 0,3 | ~26–28 | ~1,1–1,2 |
| 0,5 | ~77–84 | ~9,5–10,6 |
| 0,7 | ~147–174 | ~43–55 |

**4.2 Gerçek dedektör (öğrenme dahil), 2 gün temiz veri, 20 tekrar:** φ = 0'da her tekrarda en az bir uyarı, hiç alarm yok; φ = 0,3 ve 0,5'te **her tekrarda alarm** (öğrenme 30 veya 180 pencere fark etmiyor).

**4.3 Tespit gecikmesi (alarm, sıfır kanıttan):** sürekli 2 SS kayma ~7 pencere (70 s), 3 SS ~4 pencere, 1,5 SS ~12–13, 1 SS 30–50 pencere. Korelasyon gecikmeyi pek değiştirmiyor.

Yorum:

- Mevcut ayarlar **bağımsız pencereler** için makul; 28 Kasım verisindeki korelasyonla (hız φ ≈ 0,2–0,3, aktif oran 0,16–0,44, sayı 0,77–0,85) 48 saatlik bir dayanım testinde **yanlış alarm beklenir**. Bu yüzden 48 saat temiz su kaydı hem eşik seçimi hem demo için şart.
- Seçenekler (gerçek veri gelince, hiçbiri şimdi uygulanmadı):
  1. `baseline_report.py`'nin yaptığı gibi h'yi temiz verideki en yüksek skordan seçmek (mevcut yöntem; korelasyonu dolaylı olarak hesaba katar).
  2. σ'yı uzun dönem varyansla ölçeklemek: σ_eff = σ·√((1+φ)/(1−φ)) (AR(1) için). φ = 0,3'te ~1,36×; yanlış alarmı bağımsız duruma yaklaştırır, ama küçük kaymaları geç yakalar.
  3. Pencereyi uzatmak (ör. 30 s): korelasyon azalır, tespit 3× yavaşlar.
- Hız ve aktif oran birbirine güçlü bağlı olduğu için iki metriğin ayrı CUSUM'u bağımsız iki test değildir; tek bir toksik etki ikisini birlikte iter (iyi), tek bir artefakt (ör. ışık) da ikisini birlikte iter (kötü).
- **Yanlış negatif riski:** baseline sakin pencerelerle güncellendiği için 1 SS'den yavaş, saatlere yayılan bir düşüş kısmen baseline'a karışabilir (skor < 2 iken öğreniyor). 360 pencerelik (1 saat) kayan baseline'da medyan yavaşça kayar. Saatte < 0,5 SS'lik bir düşüş fark edilmeyebilir. Bu, kirletici deneylerinde (protokol bölüm 5) pozitif kontrolle ölçülmeli.

---

## 5. Yapılan kod değişiklikleri (eşik değişikliği yok)

### 5.1 Tekrar eden kareler (`pipeline.py`, `skip_repeated_frames = True`)

Sorun [KOD + SENTETİK]: DroidCam/ESP32 akışı donunca veya aynı kareyi tekrar gönderince her hayvan o kare için 0 hız alıyordu; donma bitince ilk hareket kapıdan büyük olduğu için izler kopuyordu. 0,8 s'lik donmada hız %9 düştü, iz sayısı 4'ten 6'ya çıktı. Uzun donmada (10 s'ye kadar, `blind_timeout_s` devreye girene kadar) bu "hız düştü" kanıtı olarak CUSUM'a girebilirdi.

Çözüm: kare bir öncekiyle piksel piksel aynıysa kare boru hattına girmez (`skipped_repeats` sayacı). Gerçek sensör gürültüsü yüzünden iki gerçek kare hiç aynı olmaz; `main.py`'deki donmuş kare kontrolü de aynı varsayımı kullanıyor. Donma tamamen sürerse pencere kapanmaz, `main.py`'nin 10 s kuralı pompa çıkışını kapatır (değişmedi).

### 5.2 Zaman boşlukları ve kare kapsamı

- `max_frame_gap_s = 1,0`: iki kare arası > 1 s ise izler sıfırlanır; pencere devam eder ve boşluğu `max_gap_s` ile bildirir, böylece seyrek ama taze kareler gelse bile pencereler kapanır ve `streamhealth.py` akışı kullanılamaz sayıp pompa çıkışını kapatabilir (ilk sürümde pencere atılıyordu; Sourcery incelemesinin haklı bulgusu üzerine düzeltildi). Önceden 5 s'lik bir takılmadan sonra kapı `max_speed × 5 s` = yüzlerce piksel oluyordu, başka hayvana bağlanma mümkündü.
- Zaman damgası öncekinden büyük değilse kare atlanır (`skipped_out_of_order`).
- `WindowMetrics.n_frames` ve `max_gap_s`: pencerenin kaç kareden yapıldığı ve en uzun boşluğu.
- Pencerenin yargılanıp yargılanmayacağına (< 5 FPS ya da > 1 s boşluk, `config.json`: `stream_min_fps`, `stream_max_gap_s`) **tek kaynak** `aquasentinel/streamhealth.py` ve `main.py`'dir (Konu 5, PR #67). Bu PR'ın ilk sürümündeki aynı amaçlı dedektör kapısı, iki ayrı kural olmasın diye kaldırıldı. `n_frames`/`max_gap_s` yalnızca bilgi olarak pencere çıktısında kaldı.
- **Güvenlik etkisi:** kötü akış `stream_bad_timeout_s` (30 s) sürerse `main.py` izleme kaybı ilan edip heartbeat'i durduruyor → MCU pompa çıkışını kapatır (PR #67). Bu PR'ın boru hattı korumaları buna ek olarak sahte "hız düştü" kanıtının oluşmasını engeller. Alarm kilidi değişmedi.

### 5.3 Hız ölçümü ve FPS (`track.py`, `speed_interval_s`, varsayılan 0 = kapalı)

[SENTETİK] 0,3 px merkez titremesiyle gerçek hız 20 px/s iken kare-kare ölçüm: 10 FPS'te 20,8, 15 FPS'te 21,9, 30 FPS'te 26,3 px/s. Titremesiz hata < %1. Gürültülü ve JPEG sıkıştırmalı sentetik görüntüde, hareketsiz yapay hayvanın merkezi titremedi (ölçülen hız ≤ 0,1 mm/s), yani **titreme sentetikte görülmedi**; gerçek hayvanda anten/bacak hareketi, otomatik pozlama ve odak titreme yaratabilir.

Seçenek: hız, izin en az `speed_interval_s` saniye önceki noktasına olan düz mesafeden (kiriş). 0,5 s'de 10 ve 30 FPS'te sonuç %3 içinde gerçek hız, hareketsiz noktada titreme etkisi ~6 px/s'den < 1,5 px/s'ye iniyor. Bedeli: kıvrımlı yolda köşe keser (hızı düşük ölçer). Bu yüzden **kapalı bırakıldı**. Açmak için önce gerçek kayıtta iki yöntemi karşılaştırmak gerek (protokol bölüm 4, adım K3).

### 5.4 `mean_x`

Pencere çıktısına yatay konum ortalaması eklendi. Kartın CSV'sine ve Supabase'e yazılması `main.py`/telemetri işidir (bu PR'da değil, Konu 5 ile koordine).

### 5.5 Zaman damgası arayüzü (Konu 5 için öneri)

`Pipeline.process(t_s, frame)` zaten zaman damgası alıyor. Kart bugün kareyi **aldığı anı** (`time.monotonic()`, kare geldikten sonra) veriyor; kameranın **çektiği an** değil. Ağ gecikmesi sabitse hız etkilenmez; gecikme oynarsa (Wi-Fi, ffmpeg tamponu) hız örnekleri gürültülenir. Öneri: kamera katmanı `(frame, t_capture)` döndürsün; MJPEG'de çekim zamanı yoksa alış zamanı kalır, ama alışlar arası sürenin dağılımı (`max_gap_s`, FPS) kaydedilsin. Bu PR yakalama koduna dokunmuyor.

---

## 6. Doğrulanamayanlar (fiziksel test gerekiyor)

| Konu | Neden şimdi bilinemez | Test |
|---|---|---|
| Gerçek merkez titremesi ve FPS etkisi | Gerçek kamera, gerçek hayvan | Protokol K2–K3 |
| Hareketsiz (anestezili/ölü) hayvanın "aktif" sayılmaması | Sentetikte doğru; gerçekte titreme olabilir | Protokol K2 |
| mm/px ve `active_threshold`'un anlamı | #53 kalibrasyon yok | Rehber 06, cetvel/milimetrik kâğıt |
| Gerçek pencere korelasyonu ve yanlış alarm oranı | ≥ 48 saat temiz su kaydı yok | Protokol bölüm 3, `baseline_report.py` |
| Gerçek kirleticide tespit gecikmesi | Kirletici testi yok | Protokol bölüm 5 |
| Kalabalıkta sayım doğruluğu | Elle sayılmış kare yok | Protokol K1 |
| Akış hücresinde (4–5 mm) dikey göçün etkisi | İki hücre basıldı, cam ve su testi bekliyor | Montajdan sonra K1 tekrar |

---

## 7. Testler

`python -m pytest vision/tests -q`: PR #67 ile birleşmiş hâlde 117 test geçti (`vision/tests/test_science.py` içinde 14 yeni test). `python -m pyflakes app/python vision scripts` temiz. Yeni testler:

- tekrar eden karelerin hızı düşürmemesi ve izleri koparmaması,
- rastgele %40 kare kaybında hızın değişmemesi,
- 3 s takılmada izlerin sıfırlanması ve boşluğun raporlanması, 2 s'de bir gelen taze karelerde pencerelerin kapanmaya devam etmesi,
- sırası bozuk zaman damgası, pencere kapsam alanları, `mean_x`,
- gürültü + JPEG altında hareketsiz küçük hayvanın 0,25 mm/px'te aktif sayılmaması,
- kare-kare hızın titremeyle FPS'e bağımlılığı (bugünkü davranışın belgelenmesi), kiriş hızının FPS'ten bağımsızlığı,
- CUSUM: 2 SS kaymada ≤ 8 pencere, 3 SS'de ≤ 5; korelasyonun yanlış uyarıyı ≥ 10× artırması; gerçek dedektörün %30 düşüşü 5 pencere içinde yakalaması.
