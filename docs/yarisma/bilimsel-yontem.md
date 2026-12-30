# Bilimsel yöntem ve deney protokolü (özet)

Bu belge jüriye ve yazıya giden **yöntem çerçevesidir**: ne soruyoruz, neyi ölçüyoruz, neyi kontrol ediyoruz, sonucu neye göre "başarılı" sayacağız. Adım adım laboratuvar talimatı burada değil, mevcut rehberlerde:

- Temiz su ölçümü: [`docs/ekip/06-temel-olcumler.md`](../ekip/06-temel-olcumler.md) (#46, #52)
- Kirletici ve OECD 202 karşılaştırması: [`docs/ekip/07-kirletici-testleri.md`](../ekip/07-kirletici-testleri.md) (#47)
- Ayrıntılı temiz su baseline ve kontrollü karşılaştırma protokolü: [`docs/bilim/deney-protokolu.md`](../bilim/deney-protokolu.md); algoritma denetimi ve 28 Kasım analizi: [`docs/bilim/algoritma-denetimi.md`](../bilim/algoritma-denetimi.md); sentetik CUSUM çalışması: [`docs/bilim/cusum-calismasi.md`](../bilim/cusum-calismasi.md) (Konu 2, #68). Çelişen yer olursa **deney protokolü geçerlidir.**

Bu belgede gerçek bir ölçüm sonucu yoktur (bkz. [`iddialar.md`](iddialar.md)).

## 1. Soru ve hipotezler

**Soru:** Akış hücresindeki *Daphnia magna*'nın yüzme davranışı, suya giren bir kirleticiyi, aynı koşullardaki temiz sudan ayırt edilebilecek kadar hızlı ve tutarlı biçimde gösterir mi?

| | Hipotez | Nasıl sınanır |
|---|---|---|
| H1 | Temiz suda, sabit ışık ve sıcaklıkta, pencere metrikleri (medyan hız, aktif oran) saatler boyunca dar bir aralıkta kalır ve dedektör alarm vermez | ≥ 24 sa (hedef 48 sa) temiz su kaydı; yanlış alarm sayısı |
| H2 | Referans kirletici (NaCl) hücreye ulaştıktan sonra metrikler baseline'dan kalıcı olarak sapar ve dedektör alarm verir | Derişim başına ≥ 2 tekrar; alarma kadar süre |
| H3 | Sahte değişim (temiz kaptan temiz kaba) alarm vermez | ≥ 2 tekrar |
| H4 | Tepki süresi derişim arttıkça kısalır | 0,5×, 1×, 2× EC50 |

H0 (her biri için): kirleticili ve kirleticisiz koşular arasında alarm oranı ve metrik sapması farksızdır.

## 2. Ölçülen değişkenler

| Değişken | Tanım (kod) | Birim | Not |
|---|---|---|---|
| `speed` | Pencere içinde yeterince izlenen hayvanların ortalama hızlarının **medyanı** (`metrics.py`) | mm/s (mm/px kalibre edilince), yoksa px/s | `mm_per_px` şimdilik tahmin (#53) |
| `active_fraction` | Eşikten hızlı hayvanların oranı | 0–1 | Hareketsizlik toksik etkinin ana göstergesi |
| `n_detected`, `n_tracks` | Karede görünen hayvan sayısı (medyan), ölçülebilen iz sayısı | adet | Takip kalitesi göstergesi, alarm metriği değil |
| `mean_y` | Ortalama dikey konum | 0–1 | Işığa yönelme (phototaxis) belirtisi olabilir |
| `temp_c` | DS18B20 alınmadı. Haricî termometreyle ölçülürse forma yazın | °C | Hız sıcaklığa bağlı (Q10) |
| `fps` | Gerçek işleme hızı | kare/s | Düşük FPS hız ölçümünü bozar |

Pencere 10 sn. Dedektör: robust z (medyan, MAD) + iki taraflı CUSUM, `k = 1`, uyarı `h = 4`, alarm `h = 7`, öğrenme 180 pencere (30 dk, kart ayarı). **Bu eşikler temiz su verisi gelmeden değiştirilmez.**

## 3. Deney tasarımı

| Unsur | Karar | Gerekçe |
|---|---|---|
| Hayvan | Aynı kültürden, benzer boyda 8–10 genç/yetişkin; her koşuda yeni hayvan | Bağımsız tekrar; aynı hayvanı tekrar kullanmak alışma ve stres taşır |
| Kültür sağlığı | Ölüm < %10, kokusuz su, yavru veriyor olmalı. **Kültür tamamen öldü. Yeni *Daphnia magna* aranıyor. Sağlıklı kültür olmadan baseline alınmaz** | Stresli hayvanın baseline'ı anlamsız |
| Alışma | 30 dk, sonra 30 dk öğrenme, sonra ≥ 30 dk NORMAL öncesi kayıt | Kirletici öncesi iç kontrol |
| Işık | Yalnızca alttan, eşit, sabit parlaklık; kabin ile dış ışık kesilir | Phototaxis (bkz. §5) |
| Sıcaklık | 20 ± 2 °C, haricî termometreyle başlangıç ve bitiş kaydı | Hız Q10 ile değişir |
| Besleme | Kayıt boyunca yok | Yem/alg yanlış tespit üretir; OECD 202 de beslemez |
| Akış | Darbeli pompa (ör. 1–3 sn / 60 sn); pompa durduktan sonra `window_s + pump_settle_s` (10 + 8 = 18 sn) dolmadan biten pencereler yargılanmaz | Sürekli akış hayvanları savurur |
| Kör/rastgele | Koşu sırası rastgele; test kabını hazırlayan, panel okumasını yapandan farklı kişi olabilirse yazılır | Beklenti yanlılığını azaltır |
| Kontrol | Sahte değişim koşusu (H3) her gün en az bir kez | Hortum değiştirme, kabarcık, sıcaklık şoku kendi başına alarm vermemeli |

## 4. Başarı ölçütleri (ön kayıt)

Yazının "sonuç" bölümünde bu ölçütlere göre **olduğu gibi** raporlanır; sonradan değiştirilmez. Ölçütü tutmayan sonuç da raporlanır.

| Ölçüt | Hedef | Ölçülemezse |
|---|---|---|
| Temiz suda yanlış alarm (H1) | 24 sa'te 0 | Sayı ve olası sebep yazılır; eşik değişikliği **yalnızca** baseline verisine dayanarak, ayrı bir veri setinde yeniden denenerek |
| Sahte değişimde alarm (H3) | 0 / tüm tekrarlar | Aynı |
| Kirleticide alarm (H2) | 1× ve 2× EC50'de tüm tekrarlarda, 2 sa içinde | "Alarm yok" sonuç olarak yazılır |
| Hayvan sağlığı | Koşu sonunda hareketsiz/ölü oranı temiz su koşularında ≤ %10 | Hücre/akış ayarı gözden geçirilir |

Tekrar sayısı küçük (n = 2–3) olduğundan istatistiksel anlamlılık **iddia edilmez**; sonuçlar "ön çalışma / kavram kanıtı" diye sunulur, tüm koşular tek tek tabloda verilir.

## 5. Karıştırıcı etkenler (alternatif açıklamalar)

Bir metrik değişimi görüldüğünde, "kirlilik" demeden önce şunlar elenmelidir. 28 Kasım kaydındaki düşüş bu yüzden **kirlilik sayılmıyor** ve tek nedeni de henüz bilinmiyor.

| Etken | Belirtisi | Nasıl ayırt edilir / kontrol edilir |
|---|---|---|
| Phototaxis / yönlü ışık | `mean_y` kayar, `n_detected` düşer, hayvanlar bir uçta toplanır | Eşit alt ışık, kabin, ilk 15 dk toplanma notu |
| Takip kaybı (üst üste binme, kenar, odak dışı) | `n_tracks` / `n_detected` oranı düşer, hız sıçrar | `n_tracks` kaydı; hayvan sayısını 8–10'da tutmak; 4/5 mm derinlik |
| Düşük/değişken FPS, düşen kareler | `fps` düşer, hız yanlı | `fps` sütunu; Konu 5 gerçek kare zamanını inceliyor |
| Sıcaklık | Haricî ölçüm varsa hızla karşılaştır | Sıcaklık kaydı, 20 ± 2 °C, gerekirse Q10 telafisi (ölçülünce) |
| Oksijen azalması / su bayatlaması | Saatler içinde yavaş düşüş, yüzeye çıkma | Darbeli akışla su yenilenmesi; uzun koşuda kontrol kabı |
| Açlık / yaşlanma / gün ritmi | Yavaş sürüklenme | Rolling baseline bunu takip eder; koşular aynı saat aralığında |
| Kültür stresi | Baştan düşük aktivite, ölümler | Kültür sağlık ölçütü (§3) |
| Pompa akışı | Darbe sonrası hız sıçraması | `pump_settle_s`; darbe saatleri kayıtta |
| Kabarcık, yem, toz | Sahte "hayvan" | Ön filtre, besleme yok, renk modu eşiği |

## 6. Veri kaydı ve bütünlük

- Ham veri değiştirilmez. Kart `data/metrics.csv`'ye **ekleyerek** yazar ve `t_end_s` her uygulama başlangıcında sıfırlanır; bu yüzden **her koşudan önce** eski dosya arşiv adıyla taşınır (kartta `mv data/metrics.csv data/<önceki-koşu-adı>.csv`), uygulama yeniden başlatılır ve yeni dosya yalnızca o koşuyu içerir. Koşu dosyası `data/raw/` biçimiyle saklanır: `YYYY-MM-DD_<tür>_<no>.csv`. Aynı dosyayı iki koşu adıyla kopyalamayın (veri iki kez sayılır).
- Her koşuyla birlikte kartın `data/config.json` kopyası (gizli değer içermediği kontrol edilerek) koşu adıyla saklanır; eşikler, pencere ve öğrenme ayarı ancak böyle tekrar üretilebilir.
- Her koşunun not satırı rehber 06/07'deki CSV şablonuyla tutulur (saat, derişim, T0, gecikme, sıcaklık, hayvan sayısı, gözlem).
- Demo modu verisi gerçek telemetriye karışmaz (Konu 6 doğruluyor); yazıdaki grafikler **yalnızca** gerçek koşu CSV'lerinden üretilir ve hangi dosyadan üretildiği altına yazılır.
- Başarısız, kesilen ve "alarm yok" koşuları silinmez.

## 7. Etik ve güvenlik

- *D. magna* omurgasızdır; yine de hayvan sayısı en azda tutulur, gereksiz koşu yapılmaz.
- Kirletici olarak düşük tehlikeli NaCl; laboratuvar sorumlusunun onayı ve atık kuralları (rehber 07).
- Elektrik ve su ayrı; 12 V sistem; şalter ve sigorta (bkz. `hardware/wiring/README.md`).

## 8. Bu çalışmanın iddia etmediği şeyler

- Hangi kirletici olduğunu söylemez; yalnızca "su, hayvanların davranışını bozuyor" der.
- OECD 202'nin yerine geçtiğini söylemez; onunla **karşılaştırır** (yapılabilirse).
- Az tekrarla genelleme yapmaz.
