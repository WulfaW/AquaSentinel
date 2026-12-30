# Görev takvimi (17 Ocak 2027)

> **Teslim ve yayın 17 Ocak 2027.** Ekibin bildirdiği tarihi resmî duyurudan doğrulayın.

## Güncel plan (30 Aralık 2026)

| Tarih | İş |
|---|---|
| 1–6 Ocak | [Eksikleri](../ekip/siparis-sepeti.md) al, alt lamı yapıştır (silikon 2–3 gün kürlensin), 12 V hattını ve pompayı bağla. Yeni *Daphnia magna* ara. |
| 7–11 Ocak | 48 saat sızıntı ve malzeme testi, kamera montajı ve kalibrasyonu, temiz su kaydı. Canlı yoksa hayvansız kaydı referans diye sunmayın. Canlıyla ölçüm için güvenlik ve malzeme kontrolleri geçmeli. |
| 12–15 Ocak | Sağlıklı canlı, temiz su referansı ve laboratuvar onayı varsa kirletici koşusu ve demo çekimi. Canlı yoksa bunu açıkça söyleyip [güvenlik demosunu](../ekip/05-demo-videosu.md) çek. |
| 16–17 Ocak | Sonuçları ve iddiaları kontrol et, Project Hub'da yayımla ve Robotistan'a gönder. |

## Arşiv · 30 Aralık için eski plan

> Aşağıdaki tarihler, tedarik ve donanım varsayımları 1 Aralık planına aittir. Güncel görevler için yukarıdaki tabloyu kullanın.

**Hazırlandı: 1 Aralık 2026 (Salı).** [`docs/roadmap.md`](../roadmap.md)'deki ilk plan Ekim'de yazıldı ve donanımın Kasım'da geleceğini varsayıyordu; şu an **hiçbir parça sipariş edilmedi, hücre basılmadı.** Bu takvim o gerçeğe göre yeniden kuruldu. Kişi bazlı görevler [`docs/ekip/gorev-dagilimi.md`](../ekip/gorev-dagilimi.md) ve GitHub Issue'larında; bu dosya **tarih ve bağımlılık** görünümüdür.

### Hızlandırılamayan süreler

| İş | Süre | Not |
|---|---|---|
| Kargo (sipariş → teslim) | 2–5 gün (tahmin) | Gerçek süre siparişte görülür |
| Silikon kürlenmesi | 2–3 gün | Hücre ilk kez suya girmeden önce |
| 48 sa sızıntı + malzeme bekletme | 2 gün | Kürlenmeden sonra. Paralel yapılabilmesi için malzeme testi hücrede **değil**, ayrı kapta yapılır: aynı makaradan basılmış numune/parça + aynı silikondan kürlenmiş parça bir kap suda bekletilir, o su hayvanlara verilir. Hücre aynı anda hayvansız sızıntı testinde kalır. Ayrı parça yoksa iki test sırayla: 4 gün |
| Hayvan alışma + öğrenme | ~1 sa / koşu | |
| Temiz su baseline (D1/D2) | 24–48 sa | Kültür sağlıklıysa |
| Standart kap testi (EC50, rehber 07 Bölüm A) | 48 sa | Kirletici koşularından **önce**; derişimler buradan çıkar. Baseline ile paralel yürüyebilir (ayrı kaplar) |
| Kirletici koşusu | ~3–4 sa / koşu, ≥ 8 koşu | Sahte ×2, 3 derişim ×2 |
| Demo çekimi + kurgu | 2–3 gün | |

Kritik yol toplamı (sipariş → video) en iyi ihtimalle **~16–18 gün.** 30 Aralık'tan geriye sayınca sipariş **en geç 5–6 Aralık**'ta verilmelidir.

### Hafta hafta

| Hafta | Tarih | Donanım / biyoloji (Kerem + WulfaW) | Yazılım / doküman (WulfaW + Claude) | Kapı (bitmezse ne olur) |
|---|---|---|---|---|
| **1** | 1–7 Ara | **Sipariş (#2)** 5 Ara'ya kadar; valf (#50, 3 Ara) ve kamera (#51, 5 Ara) kararı; Kerem 4 numuneyi basar (#55); **kültürü toparla** (#3) | Konu 1–7 PR'larını incele ve birleştir (2 Ara krediler biter; incelemeyi WulfaW yapar); Telegram kurulumu (#59) | 6 Ara'da sipariş yoksa → **B planı** (aşağıda) |
| **2** | 8–14 Ara | Parçalar gelir → kablolama (#11), **G testleri** (#60); hücre v2 basılır, alt cam + silikon (kürlenme); kamera tutucusu (#57) | **Feature freeze 14 Ara.** Yalnızca hata düzeltme | G3–G13 geçmeden hayvanlı test yok |
| **3** | 15–21 Ara | 48 sa sızıntı + malzeme (#56) (15–17); mm/px (#53); **temiz su baseline** (#46, #52) 17–19; **EC50 kap testi** (rehber 07 Bölüm A, onay alındıysa) 17–19; ilk sahte değişim | Baseline analizi, eşik kararı (Konu 2 protokolüne göre); Project Hub + maker metinlerini [`iddialar.md`](iddialar.md) §4'e göre düzelt; KiCad şemasını güncelle | Baseline yoksa kirletici testi yok → video "güvenlik demosu"na döner |
| **4** | 22–28 Ara | Kirletici koşuları (#47) 22–25; 48 sa sistem dayanımı (D1) mümkünse koşularla paralel değil, ardından; **demo çekimi** (#43) 26–27 | Sonuçları yazıya işle (yalnızca gerçek CSV'lerden grafik); `build_submission.py` ile dosyalar; son gizli anahtar taraması | 28 Ara'da video yoksa elde olanla kurgula |
| **5** | 29–30 Ara | Yedek çekimler | **29 Ara yayın öncesi kapı** ([`fiziksel-dogrulama.md`](fiziksel-dogrulama.md) sonu); **30 Ara Project Hub yayını + maker.robotistan e-postası** | — |

### B planı: sipariş 6 Aralık'ı geçerse

Önce kapsamdan kesilir, kalite ve dürüstlükten kesilmez.

1. **Kesilenler sırasıyla:** OECD 202 karşılaştırması (kap testi yapılamazsa derişimler kaynağı yazılmış bir literatür EC50 değerinden alınır ve öyle etiketlenir; kaynak yoksa tek, sabit bir derişimle "doz-yanıt değil, tek doz" diye raporlanır) → 48 sa sistem dayanımı (24 sa'e iner, yazıda gerçek süre) → 0,5× EC50 koşuları → ESP32-CAM (tabletle devam).
2. **Kesilmeyenler:** güvenlik testleri (G), sızıntı + malzeme testi (M4, B2), en az bir temiz su baseline'ı, en az bir sahte değişim, en az bir kirletici koşusu, demo videosu.
3. Yazıda "yapılamadı ve neden" bölümü açıkça yazılır.

### Kararlar ve tarihleri

| Karar | Son tarih | Sahibi | Etkisi |
|---|---|---|---|
| Valf alınacak mı (#50) | 3 Ara | WulfaW | Güvenlik iddiasının kapsamı |
| Kamera (#51) | 5 Ara | WulfaW | Tutucu ölçüleri, mm/px |
| Sipariş (#2) | 5 Ara | WulfaW | Tüm takvim |
| Yeni kültür gerekiyor mu (#3) | 8 Ara | Kerem | Baseline tarihi |
| Kirletici testleri nerede (#47) | 8 Ara | WulfaW | OECD 202 bölümü |
| Dorukhan'ın rolü | 5 Ara | Ekip | İş yükü (öneri: analiz ya da video kurgusu) |
| Resmî site adresi | 21 Ara | WulfaW | Yazıdaki bağlantılar |

### Paralel PR'ların birleşme sırası (öneri)

Bu oturumda (1–2 Ara) yedi konu ayrı dallarda çalışıyor. Çakışmayı azaltmak için önerilen inceleme sırası: **Konu 1 (MCU) → Konu 4 (elektronik) → Konu 3 (mekanik) → Konu 2 (CV/CUSUM) → Konu 5 (kamera) → Konu 6 (dashboard) → Konu 7 (bu doküman seti, en son).** Konu 7 en son birleşir, çünkü [`iddialar.md`](iddialar.md) ve [`risk-matrisi.md`](risk-matrisi.md) diğerlerinin sonuçlarıyla güncellenmelidir.
