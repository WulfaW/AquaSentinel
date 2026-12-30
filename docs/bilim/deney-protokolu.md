# Bilimsel protokol: ölçüm doğrulama, temiz su baseline'ı ve kontrollü karşılaştırma

Bu protokol [rehber 06](../ekip/06-temel-olcumler.md) (temiz su) ve [rehber 07](../ekip/07-kirletici-testleri.md) (kirletici) rehberlerini **değiştirmez**, onlara bilimsel çerçeve ve eksik kontrolleri ekler. Gerekçeler: [algoritma-denetimi.md](algoritma-denetimi.md). Hiçbir adım henüz yapılmadı; tüm sonuçlar bekleniyor.

## 0. Neden bu kadar kontrol?

28 Kasım kaydında hız, sayı ve aktif oran düştü ama **neden** belirlenemedi: ışık yönlü, sıcaklık kaydı yok, oturumlar arasında düzenek değişmiş, kamera pozlaması serbest. Jüri "alarmı kirletici mi tetikledi, ışık/ısı/kamera mı?" diye sorduğunda cevap veriyle verilmeli. Bunun için her deneyde (1) ölçüm aracının kendisi doğrulanmış, (2) temiz su davranışı ve dalgalanması bilinen, (3) kirletici dışındaki her şey sabit ve kayıtlı olmalı.

## 1. Önceden yazılacaklar (deneyden önce, değiştirilmeden)

Deneye başlamadan önce Issue'ya yazın ve sonra değiştirmeyin:

- Hipotez: "X mg/L kirletici, temiz suya göre Y dakika içinde ALARM üretir; temiz suda 24 saatte 0 ALARM."
- Birincil sonuç ölçüsü: **ALARM'a kadar geçen süre** (kirletici) ve **24 saatteki ALARM/WARNING sayısı** (temiz su).
- İkincil: hız, aktif oran, sayı, `mean_x`/`mean_y`, 48 saat sonunda hareketsizlik (OECD 202 tanımı).
- Dedektör ayarları (`h_warning`, `h_alarm`, `learn_windows`, `window_s`, `active_threshold`, `mm_per_px`) ve **sürüm (commit)**. Deney sırasında ayar değişirse koşu geçersizdir.
- Hariç tutma kuralları (aşağıda, bölüm 2) ve neyin "yanlış alarm" sayılacağı.

## 2. Hayvan ve ortam kriterleri

- Aynı kültürden, benzer boyda (gözle eşleştirilmiş, mümkünse aynı yaş grubu, 24 saatten genç yavru değil) hayvanlar; her koşuda **yeni** hayvanlar.
- Kültür sağlık kontrolü (kayıt başına not): koku yok, dipte ölü hayvan < %10, son 48 saatte yavru var. Bu sağlanmıyorsa **baseline alınmaz** (1 Aralık'taki kültür durumu bu kriteri karşılamıyor).
- 24 saat aç bırakılmış ya da tamamen beslenmiş: hangisi seçildiyse tüm koşularda aynı.
- Ortam: aynı hazırlanmış su, 20 ± 2 °C, hazırlıktan sonra ≥ 24 saat havalandırılmış/dinlendirilmiş.
- Aktarma sonrası **30 dakika alışma**, bu süre analiz dışı.

## 3. Sabit tutulacaklar ve kaydedilecekler

| Değişken | Nasıl sabitlenir | Nasıl kaydedilir |
|---|---|---|
| Işık | Yalnız alttan, eşit (tracing pad); yan ışık kapalı | Deney başı ve sonu, sabit pozlamayla hücre fotoğrafı; `mean_x`/`mean_y` |
| Kamera pozlaması / beyaz dengesi / odak | Elle sabit, otomatik kapalı | Ayar ekran görüntüsü; ortam parlaklığı değişirse not |
| Sıcaklık | Oda 20 ± 2 °C, cereyan ve güneşten uzak | Haricî termometre (DS18B20 yok) başta/sonda |
| Akış | Rehber 06 adım 1'deki darbe ayarı | `config.json` yedeği |
| Hayvan sayısı | 8–10 | Başta ve sonda elle sayım |
| Hücre derinliği | Aynı hücre (4 veya 5 mm) | Not |
| Saat | Aynı gün saatinde başlat | Not |
| Olaylar | Kapı, ışık, dokunma, kap doldurma | Saatiyle not; analizde o pencereler işaretlenir |

## 4. Ölçüm aracının doğrulanması (baseline'dan önce, kısa)

Her biri bir öğleden sonra sürer. Kayıt videosu saklanır (git dışı, ortak Drive).

**K1 · Sayım doğruluğu.** 5 farklı anda kare kaydedin, iki kişi hayvanları elle saysın. Pipeline'ın `n_detected` değeriyle karşılaştırın. Kabul: ortalama mutlak hata ≤ 1 hayvan (8–10 hayvanda). Hayvanlar üst üste geldiğinde kaçırma oranı ayrıca not edilir.

**K2 · Hareketsiz hayvan.** Ölü (OECD hareketsizlik tanımına uyan) ya da hareketsiz duran hayvanlarla 5 dk kayıt; ayrıca hücreye sabit küçük renkli bir nokta (ör. turuncu kalemle cam üstüne) çizilmiş kayıt. Kabul: hareketsiz nesnelerin ölçülen hızı `active_threshold`'un **yarısından küçük**. Bu, merkez titremesinin gerçekte ne kadar olduğunu ölçer (algoritma-denetimi 5.3).

**K3 · FPS bağımlılığı.** Aynı videoyu `vision/replay.py` ile tam FPS'te ve kareler atlanarak (`--every 2`) işleyin; kare-kare ve kiriş (`--speed-interval 0.5`) yöntemleriyle. Hız farkı > %5 ise ölçümler sabit FPS'te yapılmalı ya da kiriş yöntemi açılmalı (karar Issue'da gerekçeyle).

**K4 · Ölçek (#53).** Cetvel veya milimetrik kâğıtla `vision/calibrate.py`, hücrenin üst camı takılıyken ve su doluyken. 3 ölçümün ortalaması ve yayılımı yazılır.

**K5 · Kamera kesintisi.** Kayıt sırasında akışı 3 s ve 15 s kesin. Beklenen: 3 s'de pencere atlanır (NO_DATA yok, sahte "speed down" yok), 15 s'de izleme kaybı ve pompa çıkışının kapanması. (Konu 5'in testleriyle ortak.)

## 5. Temiz su baseline'ı

Rehber 06'yı uygulayın; ek olarak:

- Toplam **≥ 48 saat**, ≥ 2 bağımsız koşu (farklı gün, yeni hayvan). İlk 30 dk alışma + 30 dk öğrenme analiz dışı.
- `python vision/baseline_report.py` ve `python vision/run_trends.py` ile: gecikme-1 korelasyonu, trend, saat saat medyanlar, sayı ile hız ilişkisi, `mean_x`/`mean_y` göçü.
- **Trend kontrolü:** 10 dakikalık medyanlarda koşu boyunca tek yönlü bir kayma (ör. hızda saatte > 1 SS) varsa önce nedeni bulunur (sıcaklık, ışık, kültür). Eşik ancak trendsiz veriyle seçilir.
- Eşik seçimi `baseline_report.py`'nin önerisiyle; bu değerler bir **doğrulama koşusunda** (≥ 24 saat, yeni hayvanlar) test edilir. Doğrulamada ALARM olursa ve nedeni notlarda yoksa eşik kabul edilmez.
- Koşu sonunda hareketsizlik ≤ %10 (OECD 202 kontrol kriteri), değilse koşu geçersiz.

## 6. Kontrollü karşılaştırma (kirletici deneyleri)

Rehber 07'deki doz-yanıt düzenine ek kontroller:

| Koşu | Amaç |
|---|---|
| **Negatif kontrol (sham):** giriş kabı aynı anda, aynı yöntemle **temiz su** ile değiştirilir | Kap değiştirmenin, dokunmanın, akış darbesinin kendisinin alarm üretmediğini göstermek |
| **Pozitif kontrol:** bilinen etkili referans madde (laboratuvarın onayladığı, ör. OECD 202'de referans olarak kullanılan) | Sistemin gerçekten tepki verdiğini göstermek |
| **Doz koşuları:** en az 3 derişim, her biri ≥ 2 tekrar | Doz-yanıt (ALARM süresi derişimle kısalıyor mu) |
| **Fiziksel karıştırıcı kontrolü:** kirletici yok, ama ışık 30 dk boyunca yandan açılır **veya** su 2–3 °C ısıtılır | Dedektörün ışık/ısı değişikliğini de alarm diye işaretleyip işaretlemediğini **dürüstçe** göstermek. İşaretliyorsa bu bir sınırlılık olarak yazılır. |

Yöntem kuralları:

- Sıra rastgele (zar/rastgele sayı), her gün en az bir negatif kontrol.
- Mümkünse kör: kabı hazırlayan kişi ile paneli izleyen/notları yazan kişi farklı; izleyen hangi kabın ne olduğunu bilmez.
- Her koşu öncesi ≥ 30 dk temiz su + öğrenme; kirletici yalnız dedektör NORMAL iken verilir.
- Zaman sıfırı: kirleticinin **hücreye ulaştığı an** (rehber 06'daki `gecikme_sn` eklenerek).

Analiz:

- Her koşu için: sıfırdan ALARM'a süre (yoksa "tespit edilmedi", süre = koşu sonu, sansürlü veri).
- Negatif kontrollerde ALARM sayısı / toplam saat = sahada yanlış alarm oranı.
- Duyarlılık = ALARM üreten kirletici koşuları / tüm kirletici koşuları; özgüllük = ALARM üretmeyen negatif kontroller / tüm negatif kontroller. Az sayıda koşuda bunları **sayı olarak** verin (ör. "6 koşunun 5'inde"), yüzde ve güven aralığıyla abartmayın.
- OECD 202 kap testi (rehber 07 bölüm A) ile karşılaştırma: aynı derişimde 48 saatlik hareketsizlik ile AquaSentinel'in ALARM süresi yan yana.

## 7. Raporlama kuralları (jüri ve Project Hub için)

- Her sayının yanında kaynağı: [KAYIT], [SENTETİK], [HİPOTEZ], [FİZİKSEL] (algoritma-denetimi'ndeki etiketler).
- Mutlak hız (mm/s) yalnız K4 kalibrasyonundan sonra; öncesinde göreli değişim (%).
- 28 Kasım kaydı **ön deneme** olarak anılır, baseline olarak değil; phototaxis "olası nedenlerden biri" olarak.
- Sentetik test sonuçları "algoritma doğrulaması" olarak, biyolojik sonuç olarak değil.
- Başarısız ya da geçersiz koşular da (nedeniyle) listelenir.
