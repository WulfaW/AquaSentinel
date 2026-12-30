# 07 · Kirletici testleri (doz-yanıt) ve OECD 202 karşılaştırması

**Amaç:** AquaSentinel'in kirli suyu **ne kadar sürede** fark ettiğini, farklı derişimlerde ölçmek ve bunu standart 48 saatlik test (OECD 202) ile karşılaştırmak. Yazının ana sonucu buradan çıkar: *"Standart test 24–48 saatte sonuç veriyor; AquaSentinel aynı kirleticiyi X dakikada fark edip suyu kesti."*

**Önkoşul:** Rehber 06 bitti: eşikler ayarlandı, `gecikme_sn` ölçüldü. **Laboratuvar sorumlusunun onayı alındı.**
**Süre:** Bölüm A 2 gün (kurulum ve 48 saatlik bekleme); Bölüm B, derişim başına yaklaşık 2–3 saat.
**Kart:** Bölüm A için gerekmez, Bölüm B için gerekli.

## Güvenlik ve etik

- **Referans madde: sodyum klorür (NaCl, analitik saflıkta).** Düşük tehlikelidir, kolay bulunur ve Daphnia için iyi bilinen bir referans maddedir. OECD'nin önerdiği potasyum dikromat ise zehirli ve kanserojendir; **kullanmayın**, ancak laboratuvar sorumlusu açıkça isteyip kendisi yönetirse kullanılabilir.
- Laboratuvarın kişisel koruyucu ekipman ve atık kurallarına uyun. Tuzlu atıklar da laboratuvarın kurallarına göre bertaraf edilir.
- **Hayvan sayısını en aza indirin:** gereğinden fazla derişim ya da tekrar yapmayın. Testten sonra hayvanlar laboratuvarın kurallarına göre uzaklaştırılır.

## Bölüm A · Kapta standart test (OECD 202'ye göre)

Bu, karşılaştırmanın "standart" tarafıdır: 24 ve 48 saatte hayvanların yarısını hareketsiz bırakan derişimi (**EC50**) bulur. Ayrıntıları laboratuvar sorumlusuyla *OECD Test Guideline 202: Daphnia sp. Acute Immobilisation Test* metninden kontrol edin.

| Ayar | Değer |
|---|---|
| Hayvanlar | **24 saatten genç yavrular.** Bir gün önce yetişkinleri ayrı bir kaba alın; ertesi sabah doğanları kullanın. |
| Kap başına | 5 yavru, hayvan başına en az 2 ml ortam (ör. 20 ml'lik kapta 5 yavru) |
| Tekrar | Her derişim için 4 kap; ayrıca 4 kontrol kabı (yalnızca ortam) |
| Derişimler | Geometrik seri, örneğin **0 · 0,5 · 1 · 2 · 4 · 8 g/L NaCl** |
| Sıcaklık | 20 ± 1 °C |
| Beslenme | Yok |
| Gözlem | 24. ve 48. saatte |

**Derişim aralığı:** Literatürde NaCl'nin Daphnia için 48 saatlik EC50 değeri birkaç g/L düzeyinde bildirilir, ama kültürden kültüre değişir. Emin değilseniz önce her derişimden **tek kapla** bir ön deneme yapın, sonra aralığı daraltın.

**Hareketsiz sayma:** Kabı hafifçe sallayın. **15 saniye içinde yüzmeyen** hayvan hareketsiz sayılır.

**Geçerlilik:** Kontrol kaplarında 48 saatte hareketsizlik **%10'u geçmemeli**. Geçerse test tekrarlanır.

`oecd202.csv` dosyasına her kap için bir satır:

```text
tarih, derisim_g_l, kap, hayvan_sayisi, hareketsiz_24s, hareketsiz_48s, sicaklik_c, not
```

Doruk bu tablodan 24 ve 48 saatlik EC50 değerlerini hesaplar.

## Bölüm B · AquaSentinel testi (akışlı)

Her **koşu** bir derişimdir ve **yeni hayvanlarla** yapılır.

### Bir koşu

1. **Hazırlık:**
   - Hücreye 8–10 yeni hayvan koyun ve giriş kabında **temiz ortam** olsun.
   - 30 dakika alışma süresinden sonra Doruk uygulamayı yeniden başlatır. Panelde **ÖĞRENİYOR**, sonra **NORMAL** görünmeli.
   - Ardından **en az 30 dakika** NORMAL'de bekleyin. Bu süre, kirleticiden önceki karşılaştırma verisidir.
2. **Test çözeltisi:** İkinci bir kapta, aynı ortama NaCl ekleyerek derişimi hazırlayın. İki kap **aynı sıcaklıkta** olsun ve test kabına etiket yapıştırın.
3. **Değişim anı (T0):**
   - Pompanın giriş hortumunu temiz kaptan alıp test kabına **hızlıca** daldırın. Hortumun ucu hep suyun içinde kalsın, yoksa hava çeker.
   - **Saati tam olarak not edin.** Telefonla saati gösteren bir fotoğraf ya da video, en güvenilir kayıttır.
4. **Bekleme:** Çözelti hücreye `T0 + gecikme_sn` anında ulaşır. Panelde **UYARI** ve **ALARM** saatlerini not edin; bunlar olay günlüğünde de kayıtlıdır.
5. **Alarmda:**
   - Pompanın durduğunu ve çıkıştaki akışı ayrı kaydedin. Su geliyorsa koşuyu durdurun.
   - Telegram mesajının geldiğini kontrol edin.
6. **Süre sınırı:** Alarm gelmezse koşuyu **2 saat** sonra bitirin ve "alarm yok" yazın. Bu da bir sonuçtur.
7. **Bitiş:**
   - Hücredeki hareketli ve hareketsiz hayvanları sayın.
   - Alarmı cihazdaki butonla sıfırlayın.
   - Hücreyi ve hortumları **temiz ortamla birkaç kez** yıkayın; tuz kalıntısı bir sonraki koşuyu bozar.
   - Hayvanları uzaklaştırın.

### Hangi koşular?

| Koşu | Neden |
|---|---|
| **Sahte değişim:** temiz kaptan **başka bir temiz kaba** geçilir | Hortum değiştirmenin kendisinin alarm vermediğini göstermek. **Alarm olmamalı.** |
| **EC50 (48 sa)** derişimi (Bölüm A'dan) | Standart testle doğrudan karşılaştırma |
| **2 × EC50** | Yüksek kirlilikte tepki süresi |
| **0,5 × EC50** | Düşük kirlilikte hâlâ fark ediyor mu? |

- Her koşu türünden **en az 2 tekrar** yapın; zaman kalırsa 3. Sahte değişim de en az 2 kez yapılır.
- Koşuların sırasını karıştırın, örneğin hep düşükten yükseğe gitmeyin.
- **İsteğe bağlı:** Bir iletkenlik ölçer varsa, çıkıştaki suyun iletkenliğiyle tuzun hücreye gerçekten ulaştığını doğrulayın.

`kirletici_notlar.csv` dosyasına her koşu için bir satır:

```text
kosu, tarih, derisim_g_l, t0, gecikme_sn, uyari_saati, alarm_saati, alarma_sure_dk, hayvan_sayisi, hareketsiz_bitis, sicaklik_c, not
```

`alarma_sure_dk` = alarm saati − (T0 + gecikme), yani çözeltinin hücreye ulaşmasından alarma kadar geçen süre.

## Veri

- Koşu bitince Doruk kartın `metrics.csv` dosyasını alır. Dosyalar ortak Drive'da `veri/kirletici/` altına konur, ör. `2026-12-10_nacl_4gl_01.csv` ve `2026-12-11_sahte_01.csv`.
- Mümkünse her koşunun alarm anını videoya çekin (rehber 05, demo videosu).

## Analiz ve yazı (Doruk)

- Her koşunun hız ve aktivite eğrileri T0'a göre hizalanır; derişime göre alarma kadar geçen süre grafiklenir.
- Bölüm A'nın 24 ve 48 saatlik EC50 değerleriyle birlikte yazının "7. Testler" bölümündeki `[YAPILACAK]` yerlerine işlenir.
- **Dürüst raporlama:** "alarm yok" sonuçları ve sahte değişim sonuçları dahil **bütün koşular** raporlanır.

## Bitti sayılır

- [ ] Bölüm A geçerli (kontrolde hareketsizlik ≤ %10); 24 ve 48 saatlik EC50 hesaplandı
- [ ] Bölüm B: sahte değişim ve 3 derişim, her biri en az 2 tekrar
- [ ] Sahte değişimlerde alarm yok, ya da varsa nedeni incelendi
- [ ] `oecd202.csv`, `kirletici_notlar.csv` ve bütün `metrics.csv` dosyaları Drive'da
- [ ] Sonuç tablosu ve grafik yazıda (EN ve TR)
