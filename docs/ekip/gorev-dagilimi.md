# Görev dağılımı (29 Kasım – 30 Aralık 2026)

Kaynaklar: [`docs/roadmap.md`](../roadmap.md), [#12 Ekip görev listesi](https://github.com/WulfaW/AquaSentinel/issues/12), [`hardware/bom.md`](../../hardware/bom.md) v3. Her görevin sorumlusu GitHub Issue'da atanır; bitince Issue'ya not düşüp kapatın. Araç olarak GitHub Issues yeterli, ayrı bir görev aracı (Linear vb.) açılmıyor.

**Durum:** Takvimde 6. haftadayız (24–30 Kas). Yazılım tarafı büyük ölçüde hazır; geriye kalan işin çoğu **donanım ve canlı hayvanla yapılan testlere** bağlı ve bunlar hızlandırılamaz. Bu yüzden siparişin ve baskıların bu hafta başlaması kritik.

## Kişiler

| Kişi | Alan | Not |
|---|---|---|
| **WulfaW** | Yazılım, test, web (dashboard, v0) | Kart kurulumu, kablolama testi, ölçümler, eşik ayarı |
| **Kerem** (@krmozsy339) | 3B baskı | Akış hücresi, kutu, kamera tutucusu, test numuneleri |
| **Dorukhan** (@Khan-Doruk) | **Rolü onaylanacak** | Şu an görev yok; istediği işleri WulfaW devredebilir |

## Kritik yol

Parça siparişi → kart ve kablolama → akış hücresi baskısı → **eşit ışıkta baseline (1–2 gün)** → kirletici testleri → demo videosu.

Zaman alan, hızlandırılamayan işler: silikonun kürlenmesi (2–3 gün), 48 saat sızıntı/bekletme testi, baseline kaydı, canlı Daphnia gözlemi. Bunların her biri başladığı gün bitiş tarihini belirler.

## Hafta hafta

| Hafta | Tarih | WulfaW (yazılım/test) | Kerem (baskı) | Sahipsiz (Dorukhan?) |
|---|---|---|---|---|
| 6 | 29 Kas – 7 Ara | Royal Green yanıtını bekle; board uygulamasını yeni koddan çalıştır; **eşit ışık baseline hazırlığı** (siyah kart, üstten ışık); mm/px için cetvel fotoğrafı | **Tolerans numuneleri** bas (cam cebi, mesh slotu, hortum dikeni, M3 boss); akış hücresi v2 STL gelince yazdır | **Sipariş (#2)**: Robotistan listesi ≈ 914 TL; kamera kararı 5 Ara; Daphnia kültürünü kontrol et (#3) |
| 7 | 8–14 Ara | Kart ve kablolama (#5, #11), pompa/MOSFET testleri; baseline kaydı başlasın; fail-safe testi (fişi çek, uygulamayı kapat) | Akış hücresi v2 (4 ve 5 mm) bas; **su sızıntı testi 48 saat** (canlısız); kutuyu gerçek parçalar gelince ölçerek bas | Silikon montajı ve kürlenme (2–3 gün); 24–48 sa bekletme suyuyla 5–10 hayvanda kontrol |
| 8 | 15–21 Ara | **Feature freeze (14 Ara).** Baseline'dan eşikleri ayarla (`vision/baseline_report.py`); kirletici testleri (#47) | Kamera tutucusunu bas (kamera gelince ölçü kesinleşir); kabin | Kirletici testi malzemeleri; demo çekimi hazırlığı |
| 9 | 22–28 Ara | Demo çekimi (#43): normal akış → kirletici → alarm → valf kapanır → fail-safe | Yedek baskılar | Çekim |
| 10 | 29–30 Ara | Son kontrol, Project Hub yayını (30 Ara) | — | — |

Tarihler 30 Aralık'a geri sayımla kaba hesaptır. Donanım sipariş gecikirse 8. hafta kayar, yazılım ise laptop ve kayıtlı videoyla ilerleyebilir.

## Görev listesi (Issue'lar)

| # | Görev | Sorumlu | Bağımlılık |
|---|---|---|---|
| #2 | Parça siparişi | WulfaW | Valf kararı ve kamera kararı (5 Ara) |
| #3 | Daphnia kültürü | Kerem | Kültür var, canlı tutulmalı |
| #4 | İlk test videoları | Kerem | #3 |
| #5 | Kart kurulumu ve uzaktan erişim | WulfaW | Kart elde |
| #10 | Akış hücresi baskı ve montaj | Kerem | v2 tasarım (Claude) |
| #11 | Kablolama ve bileşen testi | WulfaW | #2, #5 |
| #46 | Temiz suda temel ölçümler | WulfaW | #10, #11 |
| #47 | Kirletici testleri, OECD 202 | WulfaW | #46, laboratuvar sorumlusunun onayı |
| #43 | Demo videosu çekimi | WulfaW | #47 |
| #50 | Valf: Royal Green soruları | WulfaW | 3 Ara |
| #51 | Kamera kararı | WulfaW | 5 Ara |
| #52 | Eşit ışıkta baseline | WulfaW | Tablet, ışık düzeni |
| #53 | mm/px kalibrasyonu | WulfaW | Sabit kamera yüksekliği |
| #54 | Reset davranışı | WulfaW (kodu Claude) | — |
| #55 | Akış hücresi v2 + numuneler | Kerem (tasarım Claude) | — |
| #56 | 48 saat sızıntı ve malzeme testi | Kerem | #55, silikon kürlenmesi |
| #57 | Kamera tutucusu ve ışık kabini | Kerem | #51 |
| #58 | Kutu revizyonu | Kerem | Parçaların gelmesi |
| #59 | Telegram botu | WulfaW | — |
| #60 | Fail-safe testi | WulfaW | #11 |

## Claude'un tarafı (yazılım ve tasarım yardımı)

- Akış hücresi v2 (sökülebilir üst cam, montaj kulakları, sıkıştırmalı mesh, kabarcık tahliyesi, 4 ve 5 mm) ve tolerans numuneleri STL'leri
- Ayarlanabilir kamera kolu (kamera seçilince boyutlar)
- Kutu revizyonu (gerçek parça ölçüleri gelince)
- Reset davranışı (dashboard reset valfi nasıl açsın) ve MCU watchdog
- Baseline analizi, eşik önerisi ve kalibrasyon
- Valf: Royal Green üç soruya iyi yanıt verirse alınır, yoksa pompa kapatması tek kapama olarak kalır

## Açık kararlar

1. **Dorukhan'ın rolü** (şu an görev almadı).
2. **Valf:** Royal Green'e mesaj gönderildi mi?
3. **Kamera:** tablet mi, ESP32-CAM mi (5 Ara).
4. **Reset:** dashboard reset yalnızca "hazır" yapsın, valfi fiziksel düğme mi açsın? (önerilen: evet)
5. **Resmî site adresi:** `aquasentinel-jet.vercel.app` ve `aquasentinel-wulfas-projects.vercel.app` iki ayrı adres var.
