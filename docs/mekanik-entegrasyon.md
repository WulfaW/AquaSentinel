# Mekanik entegrasyon planı: tezgâh yerleşimi

Numune kabı, valf, pompa, akış hücresi + kamera tutucusu, atık kabı ve elektronik kutusunun masada nasıl duracağı. **Plan; hiçbiri birlikte kurulmadı.** Valf ve kamera henüz seçilmedi (#50, #51), pompa ve LED panel sipariş edilmedi; ölçüler parçalar gelince kesinleşir. Elektrik bağlantıları Konu 4'ün işi ([`hardware/wiring/README.md`](../hardware/wiring/README.md)); burada yalnızca yer, yükseklik, hortum ve kablo yolu var.

![Tezgâh yerleşimi](images/mekanik-yerlesim.png)

Su yolu (mimariyle aynı): **numune kabı → NC valf → peristaltik pompa → akış hücresi → atık kabı.**

## 1. Yerleşim kuralları ve nedenleri

| Kural | Neden |
|---|---|
| Islak her şey (kaplar, valf, pompa, hücre, hortumlar) **bir damlama tepsisinin içinde** | Sızıntı masaya ve kablolara değil tepsiye gider. Pompa ve valfin de suyla teması var, onlar da tepside, 2–3 cm'lik bir yükseltinin üstünde |
| Elektronik kutusu **tepsinin dışında, tepsi kenarından yüksek bir rafta, ıslak bölgeden ≥ 30 cm** | Kutu yalnızca sıçramaya dayanıklı, su geçirmez değil (`hardware/enclosure/README.md`) |
| Kutuya giren her kablo **altta bir damla halkası** yapar, kutuya arka duvarın alt deliklerinden girer | Kablo boyunca akan su halkanın en alt noktasından damlar, kutuya ulaşmaz |
| Numune kabındaki **su yüzeyi hücreyle aynı seviyede veya en fazla 5 cm aşağıda** | Peristaltik pompa durunca hortumu sıkıştırıp akışı keser, ama kap çok yüksekte olursa pompa hortumunun aşınmasıyla yerçekimi akışı riski doğar; kap alçakta olursa pompa gereksiz emiş yapar |
| **Atık hortumu hücreden çıktıktan sonra önce hücrenin üstüne kadar bir tepe yapar**, sonra atık kabına iner; ucu **sıvının üstünde, açık** kalır | Tepe olmazsa aşağı inen hortumdaki su bir sifon gibi hücreyi emer: hücreye hava girer, kabarcık olur ve conta ters yönde zorlanır. Açık uç sifonu kırar |
| Hortumlar **kısa** | 3 mm iç çaplı hortum metre başına ~7 mL su tutar; uzun giriş hortumu yeni numunenin hücreye gelişini geciktirir (2. bölüm) |
| Pompa **yumuşak bir ped** üstünde (köpük, lastik), kamera tutucusuyla **aynı yüzeye sert temas etmeden** | Pompa titreşimi tutucuya geçerse görüntü sallanır ve hız ölçümü bozulur |
| Hücre, LED panel ve tutucu **mat siyah ışık kabininin** içinde; kabinde hortum ve kamera kablosu için yarık | Oda ışığı gün içinde değişir ve hayvanlar yandan gelen ışığa göre yer değiştirebilir (28 Kas kaydı, rehber 06) |
| DS18B20 sıcaklık probu **hücrenin yanında, kabinin içinde** | LED panelin hücreyi ısıtıp ısıtmadığını görmek için |
| LED panel kendi USB adaptöründe (BOM #22) | Pompa çalışınca 12 V hattı dalgalanır; ışık titremesin |

## 2. Gecikme ve akış (hesap, ölçüm değil)

Pompanın darbe hacmi README'deki tahmine göre (3 sn ≈ 4 mL, yani **~1,3 mL/sn**); gerçek değer ilk ıslak testte ölçülecek (rehber 06).

| Büyüklük | Değer | Hesap |
|---|---|---|
| 3 mm iç çaplı hortum hacmi | ~7 mL/m | π × 1,5² mm² |
| Hücre hacmi (plenumlar dahil) | 3,0 mL (4 mm), 3,7 mL (5 mm) | model |
| 1 sn darbe | ~1,3 mL | tahmin |
| 40 cm giriş hortumu (valf + pompa dahil) | ~2,8 mL ≈ **2 darbe** | yeni numunenin hücreye ulaşması |
| Hücre suyunun ~%95'inin yenilenmesi | ~3 hücre hacmi ≈ 9 mL ≈ **7 darbe** | karışık hacim varsayımı |
| `pump_on_s = 1`, `pump_period_s = 60` ile | **≈ 9 dakika** | kirletici geldikten sonra hücredeki suyun çoğunun değişmesi |
| Darbe sırasında haznede ortalama akış | ~22 mm/sn | 1,3 mL/sn ÷ (15 × 4 mm²) |
| Delik içinde akış hızı | ~0,66 m/sn | 1,3 mL/sn ÷ 2,0 mm² |
| Hücre ve hortumlarda basınç kaybı | < 1 kPa | Poiseuille; conta için önemsiz |

Sonuçlar: (1) Algılama süresi iddiası bu taşıma gecikmesini de içermeli (Konu 2 ve 7). (2) Darbe sırasında haznedeki akış hayvanların yüzme hızlarıyla aynı mertebede; bu yüzden `pump_settle_s` ile darbe sonrası ölçümün yargılanmaması doğru yaklaşım. (3) Giriş hortumu ne kadar kısa olursa o kadar iyi.

## 3. Montaj sırası (parçalar gelince)

1. Tepsiyi ve elektronik rafını yerleştirin; aradaki mesafeyi ölçün (≥ 30 cm).
2. Kamera tutucusu tabanını LED panelin üstüne, pencere ışıklı alanın ortasında olacak şekilde koyun. Gerekirse iki şerit çift taraflı bantla sabitleyin.
3. Hücreyi (sızdırmazlık ve 48 saat testlerinden geçmiş) tutucudaki durdurucuların arasına koyun: giriş (alçak diken) numune tarafında.
4. Hortumlar: numune kabı → valf → pompa → hücre girişi; hücre çıkışı → tepe (hücreden yüksek) → atık kabı (uç açık). Her bağlantıyı itip çekerek deneyin.
5. Valf ve pompayı yükseltinin üstüne, pompayı ped üstüne koyun. Kablolarını tepsi kenarından yukarı alıp damla halkasıyla kutuya götürün.
6. Kamerayı plakaya takın, yüksekliği ayarlayın, kalibrasyon (tutucu README'si).
7. Işık kabinini kapatın. Önce **sadece su** ile 1 saat çalıştırıp sızıntı, kabarcık ve titreşime bakın; sonra hayvanlar.

## 4. Doğrulanması gerekenler

- [ ] Pompanın gerçek darbe hacmi (mL/sn) ve hortum ölçüsünün pompanın kendi hortumuna uyması.
- [ ] Sifon kırıcı tepe ile pompa dururken hücrede kabarcık oluşmuyor.
- [ ] Pompa darbesinde görüntüde hazne kenarları kımıldamıyor.
- [ ] LED panel 1 saatte hücre suyunu ısıtmıyor (DS18B20).
- [ ] Bir bardak suyu tepsiye dökün: hiçbir kablo ve elektronik ıslanmıyor.
- [ ] Valf seçilince: valfin gövdesi ve bağlantıları bakır/pirinç içermiyor (#50).
