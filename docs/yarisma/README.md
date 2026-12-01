# Yarışma hazırlık dosyaları

Teslim ve yayın: **30 Aralık 2026** (Arduino UNO Q Türkiye İnovasyon Proje Yarışması, Project Hub + maker.robotistan). Puanlama ve yükleme listesi: [`docs/competition-checklist.md`](../competition-checklist.md). Yazı taslakları: [`docs/project-hub/`](../project-hub/).

| Dosya | Ne için | Kim kullanır |
|---|---|---|
| [`iddialar.md`](iddialar.md) | **Doğrulanmış ve doğrulanmamış iddialar**, taslaklardaki düzeltilecek cümleler. Yazıya giren her cümle buna dayanır. | Herkes, yazıyı yazan |
| [`bilimsel-yontem.md`](bilimsel-yontem.md) | Hipotezler, değişkenler, kontroller, karıştırıcı etkenler, önceden belirlenmiş başarı ölçütleri | Yazı, jüri, laboratuvar |
| [`fiziksel-dogrulama.md`](fiziksel-dogrulama.md) | Donanımda yapılacak testlerin listesi (güvenlik, mekanik, biyoloji, ölçüm, dayanım) ve yayın öncesi kapı | Laboratuvar |
| [`dayanim-testi-48s.md`](dayanim-testi-48s.md) | Yazdırılabilir 48 saat test formu (sızıntı / malzeme / sistem) | Laboratuvar |
| [`risk-matrisi.md`](risk-matrisi.md) | Proje riskleri + arıza senaryoları (FMEA) | Planlama, jüri |
| [`juri-sorulari.md`](juri-sorulari.md) | Olası jüri soruları ve kanıta bağlı cevaplar | Sunum |
| [`takvim.md`](takvim.md) | 30 Aralık'a gerçekçi takvim, kapılar, B planı | Planlama |

Sistem mimarisi: [`docs/architecture.md`](../architecture.md). Laboratuvar adımları: [`docs/ekip/`](../ekip/) rehberleri 01–08.

## Bu dosyalarda olmayanlar (başka çalışmalarda)

1–2 Aralık'ta paralel yürüyen konuların çıktıları kendi PR'larında gelir; birleşince buradan bağlantı verilecek:

- MCU arıza enjeksiyonu (fault injection) test planı ve watchdog araştırması: Konu 1
- Ayrıntılı temiz su baseline protokolü, 28 Kasım analizi, sentetik CUSUM FP/FN testleri: Konu 2
- Hücre v2 bağımsız denetimi, numune başarısızlığında alternatifler, kamera tutucusu, mekanik entegrasyon: Konu 3
- BOM/kablolama denetimi, PWM temizliği, görselli montaj rehberi: Konu 4
- Kamera akışı (DroidCam/ESP32-CAM), FPS ve gecikme: Konu 5
- Supabase/RLS denetimi, sunum modu: Konu 6

## Kural

Fiziksel olarak test edilmemiş hiçbir şey bu dosyalarda "doğrulandı" diye yazılmaz. Sonuç uydurulmaz; boş alanlar `[DOLDUR]` olarak kalır.
