# Üretim ve montaj paketi (Kerem için)

Bu klasör, AquaSentinel'in basılacak parçalarını tek yerde toplar: hangi dosya, hangi ayarla, kaç adet, hangi vida ile, ne zaman ve hangi testten sonra. **Hiçbir parça henüz basılıp denenmedi.** Buradaki bütün ölçüler, gramajlar ve görseller depodaki STL dosyalarından hesaplanmıştır, fiziksel ölçüm değildir. Bir parça yalnızca kendi kabul kriterleri gerçek baskıda sağlanıp sonuç #55'e yazılınca onaylanır; bu paket hiçbir parçaya "üretime hazır" demez.

| Dosya | Ne işe yarar |
|---|---|
| [`baski-tablosu.md`](baski-tablosu.md) | **Ana tablo.** Numaralı parça listesi (P01–P44, X01), her parçanın dosyası, revizyonu, görevi, adedi, malzemesi, baskı yönü, katman/duvar/dolgu, destek, tahmini filament, montaj malzemesi, kabul kriterleri ve durumu. Ayrıca vida/somun toplamı (H01–H18) ve filament/maliyet hesabı |
| [`parts.csv`](parts.csv) | Aynı tablo, Excel/Sheets için (her dosya varyantı ayrı satır) |
| [`teknik-cizimler.pdf`](teknik-cizimler.pdf), [`cizimler/`](cizimler/) | Her parça için bir A4 sayfa: üstten, önden, yandan görünüş, A-A kesiti, dış ölçüler, delik ve somun yuvası konumları (parçanın köşesinden, kumpasla ölçülebilir) |
| [`montaj-rehberi.md`](montaj-rehberi.md) | Adım adım, görselli montaj: akış hücresi, görüntüleme istasyonu, elektronik kutusu, bütün cihazın tezgâh montajı |
| [`numune-duzeltme.md`](numune-duzeltme.md) | Numune başarısız olursa: belirti, ölçüm, önce bedava çözüm, sonra parametre değişikliği |
| [`gorunumler/`](gorunumler/) | Bütün cihaz (`cihaz-montajli.png`, `cihaz-patlatilmis.png`), hücre ve istasyon için montajlı (üst, ön, yan, izometrik) ve patlatılmış görünümler, montaj adımı görselleri |
| [`FINAL_PRINT_PACKAGE/`](FINAL_PRINT_PACKAGE/) (+ zip) | **Kerem'e verilecek paket**: 01 şimdi bas (4 numune), 02 numuneler geçince, 03 ölçüm sonrası, 04 montaj rehberi, 05 teknik çizimler, 06 tam cihaz modeli, 07 ölçüm formu. Bu klasörden yeniden üretilir, elle düzenlenmez |
| [`parts.py`](parts.py) | Paketin tek kaynağı: parça ve malzeme kaydı. Yeni STL eklenince buraya eklenir |
| [`build_package.py`](build_package.py), [`render3d.py`](render3d.py) | Tabloları, çizimleri ve görselleri STL'lerden yeniden üretir |

## Durum etiketleri

| Etiket | Anlamı |
|---|---|
| **Baskıya hazır (deneme)** | Şimdi basılabilir, çünkü amacı bir şeyi denemek (numuneler). Sonucu #55'e yazın |
| **Numuneler geçince** | Tasarım tamam ama önce belirtilen numuneler ve ölçümler geçmeli |
| **Ölçüm bekliyor** | Gerçek bir parçanın (kart, modül, kamera, valf) ölçüsü bilinmeden basmayın |
| **Basılmaz (eski)** | Depoda tarih için duruyor, yerine yenisi var |

## Baskı sırası

1. **Lamı ölçün** (uzunluk × genişlik × kalınlık, kumpas). 75 × 25 ise `stl/v2/`, 76 × 26 ise `stl/v2/slide_76x26/` dosyaları. Başka ölçüyse söyleyin, dosya yeniden üretilir.
2. **Numuneler P01–P04** (toplam ~7 g, ~45 dk). Her birinin kabul kriterlerini [`baski-tablosu.md`](baski-tablosu.md)'den işaretleyin. Başarısız olanı [`numune-duzeltme.md`](numune-duzeltme.md)'ye göre düzeltin, **geçmeden hücreye geçmeyin**.
3. **Akış hücresi P05 (4 mm) + kelepçe P06 (3 mm).** Önce bu ikili: Konu 3 doğrulamasının tahminine göre 3 mm kelepçe 2 mm'den yaklaşık %40 daha az esner. 5 mm hücre (P07/P08) yalnızca 4 mm hücrede kabarcık kalırsa.
4. Hücre sızdırmazlık ve 48 saat testlerinden geçince **basılmış hücreyi ölçün**, ±0,3 mm içindeyse **kamera tutucusu P09 + P10**.
5. **Elektronik kutusu P11 + P12** (+ P13 plaka, P14 ayaklar): UNO Q'yu kâğıt çıktıya tutup USB-C ve LED matris konumunu, MOSFET modüllerinin ölçüsünü kontrol ettikten sonra.
6. **Tezgâh parçaları P15–P41**: "Baskıya hazır (deneme)" olanlar (LED köşe yuvası, difüzör çerçevesi, kabin açıları) her an basılabilir. "Ölçüm bekliyor" olanlar ancak tablodaki ölçü (tepsi, pompa, valf, kaplar, kamera; `hardware/parts/interfaces.json` M01–M21) alınınca. Alternatifler (adedi 0) yalnızca gerekirse.

Toplam (bir tam cihaz, varsayılan seçenekler): yaklaşık **570 g PLA**, %30 yeniden baskı payıyla ≈ 740 g, yani tek 1 kg makaranın altında. Ekipteki PLA yeterli; **filament satın almaya gerek yok** (önce makarayı tartın). PETG yalnızca PLA hücre numunesi sızdırırsa veya PLA kutu 45 °C'yi geçerse, onayla. Ayrıntı [`baski-tablosu.md` §4](baski-tablosu.md#4-filament-ve-maliyet).

## Genel baskı kuralları (suyla temas eden parçalar)

- **Doğal veya düz renk PLA** (parlak, metal/ahşap/karbon katkılı, "silk" değil). Suya bir şey geçerse Daphnia sahte "kirlilik" sinyali verir.
- %100 dolgu, 4 duvar, sıcaklık filament aralığının üst tarafı (katman yapışması = su geçirmezlik). Tabla 60 °C, pürüzsüz yüzey.
- **Sıcak su kullanmayın**: PLA ~55–60 °C'de yumuşar.
- Silikon yapışacak yüzeyleri 400 kum zımpara + izopropil.
- Bütün ıslak parçalar ve silikon için **48 saat bekletme testi** zorunlu ([rehber 04 §6](../../docs/ekip/04-akis-hucresi.md)).

## Yeniden üretme

```bash
pip install manifold3d trimesh numpy matplotlib
python hardware/production/build_package.py            # tablolar + çizimler + görseller (~1 dk)
python hardware/production/build_package.py --final    # + FINAL_PRINT_PACKAGE/ ve zip (tam derlemeden sonra)
python hardware/production/build_package.py --tables   # yalnızca tablolar
python hardware/production/build_package.py --check    # CI: dosyalar var mı, kapalı tek parça mı, tablolar ve nihai paket güncel mi
```

Bir STL değişince veya eklenince `parts.py`'yi güncelleyip `--tables` çalıştırın; CI eskimiş tabloyu reddeder. Kayıtta olmayan STL dosyaları betik çıktısında listelenir.

## Diğer mekanik çalışmalarla bağlantı

- Montaj parçaları (P15–P44) [`hardware/parts/`](../parts/) kaynağından otomatik okunur (ayarlar `PARCALAR.md`, ölçüler `interfaces.json`); orada değişince `--tables` yeterli.
- Bütün cihaz görünümleri [`hardware/assembly/assembly.py`](../assembly/assembly.py) modelinden çizilir; etiketler bu paketin P numaralarıdır.
- Tablodaki "Konu 3 denetimi" sütunu [`hardware/audit/REPORT.md`](../audit/REPORT.md)'den gelir; bloklayıcı bulgusu olan parça "deneme" dışında hiçbir duruma çıkamaz. Ayrıntı: [`docs/mekanik-dogrulama.md`](../../docs/mekanik-dogrulama.md).
- Tepsi içindeki parçaların (P35 LED köşe yuvası, P39 kabin konum ayağı, P21–P23 hortum klipsleri) M3 delikleri var ama tepsi delinmez: bunlar çift taraflı bantla sabitlenir, vida sayımına girmez.
