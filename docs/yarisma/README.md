# Yarışma hazırlık dosyaları

Teslim ve yayın: **17 Ocak 2027** (Arduino UNO Q Türkiye İnovasyon Proje Yarışması, Project Hub + maker.robotistan). Tarihi ekip bildirdi, resmî duyuru doğrulanacak. Puanlama ve yükleme listesi: [`docs/competition-checklist.md`](../competition-checklist.md). Yazı taslakları: [`docs/project-hub/`](../project-hub/).

| Dosya | Ne için | Kim kullanır |
|---|---|---|
| [`iddialar.md`](iddialar.md) | **Doğrulanmış ve doğrulanmamış iddialar**, taslaklardaki düzeltilecek cümleler. Yazıya giren her cümle buna dayanır. | Herkes, yazıyı yazan |
| [`bilimsel-yontem.md`](bilimsel-yontem.md) | Hipotezler, değişkenler, kontroller, karıştırıcı etkenler, önceden belirlenmiş başarı ölçütleri | Yazı, jüri, laboratuvar |
| [`fiziksel-dogrulama.md`](fiziksel-dogrulama.md) | Donanımda yapılacak testlerin listesi (güvenlik, mekanik, biyoloji, ölçüm, dayanım) ve yayın öncesi kapı | Laboratuvar |
| [`dayanim-testi-48s.md`](dayanim-testi-48s.md) | Yazdırılabilir 48 saat test formu (sızıntı / malzeme / sistem) | Laboratuvar |
| [`risk-matrisi.md`](risk-matrisi.md) | Proje riskleri + arıza senaryoları (FMEA) | Planlama, jüri |
| [`juri-sorulari.md`](juri-sorulari.md) | Olası jüri soruları ve kanıta bağlı cevaplar | Sunum |
| [`takvim.md`](takvim.md) | Ocak planı ve arşivdeki Aralık takvimi | Planlama |

Sistem mimarisi: [`docs/architecture.md`](../architecture.md). Laboratuvar adımları: [`docs/ekip/`](../ekip/) rehberleri 01–09.

## İlgili ayrıntılı belgeler (1 Aralık çalışmaları)

- MCU senaryo denetimi, fault injection test planı, watchdog araştırması: [`docs/mcu-fault-injection-plan.md`](../mcu-fault-injection-plan.md) (#69)
- Algoritma denetimi ve 28 Kasım analizi: [`docs/bilim/algoritma-denetimi.md`](../bilim/algoritma-denetimi.md); deney protokolü: [`docs/bilim/deney-protokolu.md`](../bilim/deney-protokolu.md); CUSUM çalışması: [`docs/bilim/cusum-calismasi.md`](../bilim/cusum-calismasi.md) (#68)
- Hücre v2 bağımsız denetimi ve alternatifler: [`docs/mekanik-denetim.md`](../mekanik-denetim.md); mekanik yerleşim: [`docs/mekanik-entegrasyon.md`](../mekanik-entegrasyon.md); kamera tutucusu: [`hardware/camera-holder/`](../../hardware/camera-holder/) (#66)
- Kablolama denetimi ve görselli montaj rehberi: [`hardware/wiring/README.md`](../../hardware/wiring/README.md), [rehber 09](../ekip/09-elektronik-montaj.md) (#65)
- Kamera akışı testleri: [`docs/camera-stream-tests.md`](../camera-stream-tests.md) (#67)
- Supabase/RLS güvenlik denetimi: [`dashboard/supabase/SECURITY-AUDIT.md`](../../dashboard/supabase/SECURITY-AUDIT.md) (#62); sunum modu (#63)

## Kural

Fiziksel olarak test edilmemiş hiçbir şey bu dosyalarda "doğrulandı" diye yazılmaz. Sonuç uydurulmaz; boş alanlar `[DOLDUR]` olarak kalır.
