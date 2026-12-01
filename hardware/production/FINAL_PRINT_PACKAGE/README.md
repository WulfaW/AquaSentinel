# AquaSentinel nihai baskı paketi

**51 STL dosyası** (lam seçenekleri dahil), hepsi **PLA**. **Hiçbir parça henüz basılıp denenmedi**; boyutlar ve gramajlar STL'lerden hesaplandı, fiziksel ölçüm değildir.

| Klasör | İçerik |
|---|---|
| `01_PRINT_NOW` | Şimdi bas: 4 numune (P01–P04). Lam 75×25 mi 76×26 mı ölçüp `lam_*` klasörünü seçin |
| `02_PRINT_AFTER_COUPON_TESTS` | Numuneler geçince: 4 mm hücre + 3 mm kelepçe, kamera tutucu, deneme parçaları |
| `03_PRINT_AFTER_MEASUREMENTS` | **Ölçüm bekleyenler**: gereken ölçüler `LISTE.md`'de, formu 07'ye doldurun |
| `04_ASSEMBLY_GUIDE` | Montaj rehberi (10 adım), numune düzeltme, baskı tablosu (vida/somun dahil) |
| `05_TECHNICAL_DRAWINGS` | Parça başına teknik çizim (PDF + PNG), cihaz genel düzeni |
| `06_FULL_DEVICE_MODEL` | Tam cihaz 3B modeli (GLB), patlatılmış model, renderlar |
| `07_MEASUREMENT_FORM` | Tek ölçüm formu (MD + CSV) ve numune sonuç listesi |

## Baskı kuralları (suyla temas eden parçalar)

- Doğal veya düz renk **PLA** (silk, metal/ahşap katkılı değil); %100 dolgu, 4 duvar, 0,2 mm katman, tabla 60 °C. Her parçanın kendi ayarı `LISTE.md`'de.
- Sıcak su kullanmayın (PLA ~55–60 °C'de yumuşar). Silikon yüzeyleri 400 kum zımpara + izopropil.
- Islak parçalar ve silikon için 48 saat bekletme testi zorunlu.
- Numune sonuçlarını Issue #55'e, ölçüleri 07'deki forma yazın. PETG yalnızca PLA hücre sızdırırsa (önce onay alın).
- Tepsi içindeki parçalar (LED köşe, kabin ayakları, hortum klipsleri) vidalanmaz, çift taraflı bantla sabitlenir.
