# Görev dağılımı (30 Aralık 2026 – 17 Ocak 2027)

Kaynaklar: [`docs/roadmap.md`](../roadmap.md), [#12 Ekip görev listesi](https://github.com/WulfaW/AquaSentinel/issues/12), [`hardware/bom.md`](../../hardware/bom.md). Her görevin sorumlusu GitHub Issue'da atanır; bitince Issue'ya not düşüp kapatın. Araç olarak GitHub Issues yeterli, ayrı bir görev aracı (Linear vb.) açılmıyor.

**Durum:** Kartta uygulama çalışıyor, FAILSAFE'te buzzer ötüyor, Telegram grubuna uyarılar geliyor. D4 bağlı, tüm sistemde denenmedi. Pompa 12 V adaptör bekliyor. Kültür tamamen öldü; yeni *Daphnia magna* aranıyor.

## Kişiler

| Kişi | Alan | Not |
|---|---|---|
| **WulfaW** | Yazılım, test, web (dashboard, v0) | Kart kurulumu, kablolama testi, ölçümler, eşik ayarı |
| **Kerem** (@krmozsy339) | 3B baskı | Akış hücresi, kutu, kamera tutucusu, test numuneleri |
| **Dorukhan** (@Khan-Doruk) | **Rolü onaylanacak** | Şu an görev yok; istediği işleri WulfaW devredebilir |

## Kritik yol

Eksikler → alt cam ve silikon → sızıntı ve malzeme testi → **eşit ışıkta baseline (1–2 gün)** → koşullar uygunsa kirletici testleri → demo videosu.

Zaman alan, hızlandırılamayan işler: silikonun kürlenmesi (2–3 gün), 48 saat sızıntı/bekletme testi, baseline kaydı, canlı Daphnia gözlemi. Bunların her biri başladığı gün bitiş tarihini belirler.

## Hafta hafta

| Hafta | Tarih | WulfaW (yazılım/test) | Kerem (baskı) | Sahipsiz (Dorukhan?) |
|---|---|---|---|---|
| 1 | 1–6 Oca | [Eksikler](siparis-sepeti.md), 12 V ve pompa bağlantısı | Alt lam ve silikon (2–3 gün kürlenme), yeni kültür ara | Montaj çekimi |
| 2 | 7–11 Oca | Kamera kalibrasyonu, güvenlik testleri, temiz su kaydı | 48 sa sızıntı ve malzeme testi, kamera tutucusu | Işık düzeni |
| 3 | 12–15 Oca | Koşullar uygunsa kirletici koşusu ve demo; canlı yoksa açıkça canlısız güvenlik demosu | Yedek baskılar | Çekim |
| 4 | 16–17 Oca | Son kontrol ve yayın | — | — |

[Takvim](../yarisma/takvim.md) ekip bildirimine dayanıyor; resmî duyuru doğrulanacak.

## Görev listesi (Issue'lar)

| # | Görev | Sorumlu | Bağımlılık |
|---|---|---|---|
| #2 | Eksik parçalar | WulfaW | [Liste](siparis-sepeti.md) |
| #3 | Yeni Daphnia magna bul | Kerem | Kültür tamamen öldü |
| #4 | İlk test videoları | Kerem | #3 |
| #5 | Kart kurulumu ve uzaktan erişim | WulfaW | Uygulama kartta çalışıyor |
| #10 | Alt lam, silikon ve ağ montajı | Kerem | İki hücre basıldı. Kuru prova geçti |
| #11 | Kablolama ve bileşen testi | WulfaW | 12 V adaptör, #5 |
| #46 | Temiz suda temel ölçümler | WulfaW | #3, #10, #11, #53 |
| #47 | Kirletici testleri, OECD 202 | WulfaW | #46, laboratuvar sorumlusunun onayı |
| #43 | Demo videosu çekimi | WulfaW | #47 veya canlısız güvenlik demosu |
| #50 | Valf alınmadı, D5 ayrıldı | WulfaW | Pompa durduğunda akışı suyla kontrol et |
| #51 | ESP32-CAM OV5640 | WulfaW | Wi-Fi çalışıyor, uzun test bekliyor |
| #52 | Eşit ışıkta baseline | WulfaW | ESP32-CAM, ışık düzeni |
| #53 | mm/px kalibrasyonu | WulfaW | Sabit kamera yüksekliği |
| #54 | Reset davranışı | WulfaW (kodu Claude) | — |
| #55 | Akış hücresi v2 + numuneler | Kerem (tasarım Claude) | İki gövde, iki kelepçe ve yalnız somun numunesi basıldı |
| #56 | 48 saat sızıntı ve malzeme testi | Kerem | #55, silikon kürlenmesi |
| #57 | Kamera tutucusu ve ışık kabini | Kerem | #51 |
| #58 | Kutu revizyonu | Kerem | Parçaların gelmesi |
| #59 | Telegram botu | WulfaW | Karttan gruba uyarılar geliyor |
| #60 | Fail-safe testi | WulfaW | #11 |

## Claude'un tarafı (yazılım ve tasarım yardımı)

- Akış hücresi v2 (sökülebilir üst cam, montaj kulakları, sıkıştırmalı mesh, kabarcık tahliyesi, 4 ve 5 mm) ve tolerans numuneleri STL'leri
- Ayarlanabilir kamera kolu (ESP32-CAM ölçüleri)
- Kutu revizyonu (gerçek parça ölçüleri gelince)
- Fiziksel reset testi ve MCU watchdog
- Baseline analizi, eşik önerisi ve kalibrasyon

## Açık kararlar

1. **Dorukhan'ın rolü** (şu an görev almadı).
2. **Resmî site adresi:** `aquasentinel-jet.vercel.app` ve `aquasentinel-wulfas-projects.vercel.app` iki ayrı adres var.
