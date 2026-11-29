# 06 · Temiz suda temel ölçümler

**Amaç:** Daphnia'ların temiz sudaki **normal** davranışını ve bu davranışın kendiliğinden ne kadar dalgalandığını ölçmek. Bu ölçüm üç şey için gerekli:
- dedektörün alarm eşiklerini **gerçek verimize** göre ayarlamak: temiz suda yanlış alarm olmamalı, kirlilik ise hızlı yakalanmalı;
- akış hücresinin ve akışın hayvanlar için **güvenli** olduğunu göstermek;
- yazının "Testler" bölümünün ilk sonucunu üretmek.

**Ne zaman:** Kart, kablolama (#11) ve akış hücresi (#10) hazır olunca; **kirletici testlerinden (rehber 07) önce**.
**Süre:** Akış ayarı yarım gün; kayıt **en az 2 × 24 saat** (ideali 48 saat), ardından bir doğrulama koşusu.
**Kart gerekli.**

## Bu ölçümden ne çıkacak?

| Sonuç | Ne işe yarar |
|---|---|
| Normal yüzme hızı ve dalgalanması | Alarm eşikleri (`h_warning`, `h_alarm`) |
| Sıcaklığın hıza etkisi (Q10) | Sıcaklık telafisi açılacak mı? |
| Temiz suda kaç yanlış alarm | Hedef: **sıfır** |
| Hayatta kalma | Hücre ve akış hayvanlara zarar veriyor mu? |
| Suyun hücreye ulaşma süresi | Kirletici testlerinde zamanlama için (rehber 07) |

## Gerekenler

- [ ] Çalışan cihaz: akış hücresi, pompa, vana, kamera, ışık (rehber 03 ve 04)
- [ ] Daphnia kültürü: aynı kültürden, benzer boyda **8–10 hayvan** (her koşu için yeni hayvanlar)
- [ ] Kültür ortamı: kayıt boyunca yetecek kadar, önceden hazırlanmış, oda sıcaklığında (aşağıdaki hesaba bakın)
- [ ] İki kap: temiz ortam (giriş) ve atık (çıkış)
- [ ] Ölçekli silindir ya da şırınga, kronometre
- [ ] Gıda boyası (birkaç damla, gecikme testi için)
- [ ] Termometre (cihazın DS18B20'si de ölçer; ikisini karşılaştırın)

## Adım 1 · Akışı ayarlayın

Pompa tam güçte dakikada yaklaşık 80 ml basar. Bu, hücredeki suyu 2 saniyede değiştirir ve hayvanları savurur. Bu yüzden pompa **kısa aralıklarla** çalışır. Ayar kartın `config.json` dosyasındadır ve Doruk uzaktan değiştirir. Örneğin `"pump_on_s": 1, "pump_period_s": 60` dakikada bir 1 saniye demektir (3 saniye yaklaşık 4 ml basar, bu da hücrenin tamamından fazla). Darbeden sonra `pump_settle_s` (varsayılan 8 saniye) boyunca ölçüm yargılanmaz: su durulur, hayvanlar sürüklenmez. Alarm olunca pompa vana ile birlikte durur.

1. **Tam akışı ölçün (hayvansız):** Pompayı sürekli çalıştırın ve çıkıştan 1 dakika boyunca su toplayın. Sonuç `tam_akis_ml_dk` olsun.
2. **Ortalama akışı hesaplayın:** `tam_akis_ml_dk × pump_on_s / pump_period_s`. Başlangıç önerisi **3 sn / 60 sn**; bu yaklaşık 4 ml/dk eder. Hücrenin izleme haznesi yaklaşık 2–3 ml'dir, yani su dakikada 1–2 kez yenilenir.
3. **Hayvanlarla deneyin (15 dakika izleyin):**
   - Pompa çalışırken hayvanlar ağa yapışıyor ya da sürükleniyorsa → `pump_on_s` kısaltılır.
   - Hayvanlar durgun, su bulanıklaşıyor ya da kabarcık birikiyorsa → aralık kısaltılır (ör. 3 sn / 30 sn).
   - Sonucu Doruk'a yazın; ayar uzaktan güncellenir.
4. **Gecikmeyi ölçün (gıda boyası):** Giriş kabına birkaç damla boya ekleyin ve kronometreyi başlatın. Boyanın hücrede görünmesi ne kadar sürüyor? Bu **`gecikme_sn`** değeri rehber 07'de kullanılacak. Sonra hücreyi temiz ortamla iyice yıkayın.

## Adım 2 · Ortam hesabı

Günlük ihtiyaç ≈ `ortalama akış (ml/dk) × 1440`. Örneğin 4 ml/dk için günde ~5,8 L, 48 saat için ~12 L. **Ortamı yarım bırakmayın:** giriş kabı boşalırsa pompa hava çeker.
- **Sıcaklık:** 20 ± 2 °C. Güneş, kalorifer ve klima akımından uzak durun.
- **Kayıt boyunca hücreye yem ya da alg vermeyin.** Kamera onları da hayvan sanabilir. OECD 202 testi de 48 saat boyunca beslemez.

## Adım 2b · Işığı eşitleyin (phototaxis)

28 Kasım'daki 2 saatlik kayıtta yan taraftan gelen ışık yüzünden hayvanlar ışığa doğru gidip kameranın görüş alanından çıktı; sayı, hız ve aktivite düştü ve baseline bozuldu. Bu yüzden:
- [ ] Yan pencere ve lambaların ışığını kapatın (siyah mukavva/kartla çevreleyin); ışık yalnızca **alttan (tracing pad) ve eşit** gelsin.
- [ ] Kamera pozlamasını ve odağı **sabitleyin** (otomatik pozlama kapalı), parlaklığı kayıt boyunca değiştirmeyin.
- [ ] Hücrenin altına ve üstüne baktığınızda parlaklık farkı olmamalı; fotoğraf çekip ışığın yatayda eşit olduğunu kontrol edin.
- [ ] Hayvanların hücrenin hangi yarısında toplandığını ilk 15 dakika not edin; hep aynı uca toplanıyorlarsa ışık hâlâ yönlü demektir.

## Adım 3 · Kaydı başlatın

1. Hayvanları hücreye aktarın ve **30 dakika** alışmalarını bekleyin.
2. Doruk'a haber verin. O, eski veriyi yedekleyip uygulamayı yeniden başlatır.
3. Panelde **ÖĞRENİYOR** görünür. **30 dakika** sonra (180 pencere) **NORMAL** olmalı; kısa öğrenme yanlış alarm üretmişti (28 Kas ölçümü).
4. Başlangıç saatini, hayvan sayısını ve sıcaklığı not edin (aşağıdaki tablo).
5. **Sonra kuruluma dokunmayın.** Işığı, kamerayı ve odanın düzenini değiştirmeyin.

## Adım 4 · Kayıt sırasında

- **Her olayı saatiyle not edin:** kapı açıldı, ışık yandı, masaya çarpıldı, giriş kabı dolduruldu. Panelde bir uyarı görülürse nedenini bu notlarla buluruz.
- Paneli günde 2–3 kez kontrol edin ve bir ekran görüntüsü alın.
- Giriş kabının seviyesini kontrol edin; atık kabının taşmadığından emin olun.

## Adım 5 · Bitiş (24 ya da 48 saat sonra)

1. **Hayatta kalmayı sayın:** Hücreyi hafifçe sarsın. 15 saniye içinde yüzmeyen hayvan **hareketsiz** sayılır; bu, OECD 202'deki tanımdır. Hareketli ve hareketsiz hayvan sayısını yazın.
2. Doruk, kartın `metrics.csv` dosyasını alır ve ortak Drive'a `veri/temel/` altına koyar. Dosya adı: `2026-12-05_temiz_01.csv` (tarih, tür, sıra).
3. Hücreyi temiz ortamla yıkayın ve hayvanları laboratuvarın kurallarına göre uzaklaştırın.

## Kaç koşu?

| Koşu | Neden |
|---|---|
| 1. ve 2. koşu (farklı günler, yeni hayvanlar), toplam **en az 48 saat** | Dalgalanmayı ve gün içi değişimi görmek |
| 3. koşu: **doğrulama**, yeni eşiklerle, en az 24 saat | Yeni eşiklerle temiz suda yanlış alarm olmadığını göstermek |

**İsteğe bağlı, Q10 ölçümü:** Oda sıcaklığı kayıt boyunca 1 °C'den az değişiyorsa sıcaklığın etkisi ölçülemez ve sıcaklık telafisi kapalı kalır. Laboratuvarda bir inkübatör varsa 18 °C ve 22 °C'de birer kısa koşu (birkaç saat) yapılabilir.

## Analiz (Doruk)

```bash
python vision/baseline_report.py 2026-12-05_temiz_01.csv 2026-12-07_temiz_02.csv
```

Rapor, verinin dalgalanmasını, Q10'u, mevcut eşiklerle kaç yanlış alarm olacağını ve **önerilen eşikleri** verir. Önerilen değerler kartın `config.json` dosyasına `"h_warning"` ve `"h_alarm"` olarak yazılır; Q10 ölçülebildiyse `"q10"` de. Panel bundan sonra yeni eşikleri çizer.

## Koşu notları

Ortak klasördeki `temel_notlar.csv` dosyasına her koşu için bir satır ekleyin:

```text
kosu, baslangic, bitis, hayvan_sayisi, boy_yas, ortam, sicaklik_min_c, sicaklik_max_c, pompa_ayari, ortalama_akis_ml_dk, gecikme_sn, hareketli_bitis, hareketsiz_bitis, olaylar
```

## Bitti sayılır

- [ ] En az 2 koşudan toplam **en az 48 saat** temiz su verisi Drive'da
- [ ] Her koşuda hayvanların **en az %90'ı** hareketli. OECD 202'de kontrol grubunda hareketsizlik %10'u geçmemeli; geçerse hücre, akış ya da ortam gözden geçirilir.
- [ ] Rapor çalıştırıldı, eşikler kartta ayarlandı
- [ ] Doğrulama koşusunda yanlış alarm yok, ya da her uyarının nedeni notlarda var
- [ ] Gecikme (`gecikme_sn`) ölçüldü ve rehber 07 için yazıldı
- [ ] Sonuçlar ve fotoğraflar Issue'da
