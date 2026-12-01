# 04 · Akış hücresi: baskı ve montaj

**Amaç:** Akış hücresini basmak, cam lamları ve filtre ağını yapıştırmak, sızdırmazlığını ve Daphnia için güvenli olduğunu test etmek.

**Süre:** Numuneler ~45 dakika + hücre ve kelepçe baskısı ~2 saat + montaj 1 saat + silikonun kuruması **2–3 gün** + 48 saatlik güvenlik testi. Silikonun kuruma süresi yüzünden bu işe erken başlamak önemli.

Teknik ayrıntılar: [`hardware/flow-cell/README.md`](../../hardware/flow-cell/README.md)

![Akış hücresi v2 kesitleri](../../hardware/flow-cell/preview_v2_d4.png)

**Bu rehber v2 içindir (üst cam sökülebilir).** Dosyalar: [`hardware/flow-cell/stl/v2/`](../../hardware/flow-cell/stl/v2/). Eski yapıştırmalı sürüm (v1) için README'ye bakın.

## Gerekenler

- [ ] Basılmış parçalar: **önce 4 küçük numune** (`coupon_frame_fit`, `coupon_ear`, `coupon_mesh_slot`, `coupon_barb`), sonra `flow_cell_v2_d4.stl` + `clamp_d4.stl`, mümkünse 5 mm (`flow_cell_v2_d5.stl` + `clamp_d5.stl`)
- [ ] **4 adet M3 × 8 mm vida ve 4 adet M3 somun** (her hücre için)
- [ ] 2 cam lam (75 × 25 mm) her hücre için
- [ ] Akvaryum silikonu (%100 silikon, **küf önleyici katkısız**)
- [ ] ~200 µm naylon veya paslanmaz çelik ağ
- [ ] 3 mm iç çaplı silikon hortum
- [ ] İzopropil alkol, kürdan, maket bıçağı, makas
- [ ] Lamların üzerine koymak için küçük bir ağırlık

## 0a · Önce lamı ölçün

Kumpasla elinizdeki cam lamın **uzunluk × genişlik × kalınlığını** ölçün. Cep 75 × 25 mm lam içindir; Türkiye'de satılan lamların çoğu **26 × 76 mm** ve cebe **girmez**. 76 × 26 ise bütün parçaları (hücre, kelepçe, `coupon_frame_fit`) [`stl/v2/slide_76x26/`](../../hardware/flow-cell/stl/v2/slide_76x26/) klasöründen basın. Başka bir ölçü çıkarsa Issue'ya yazın, dosyaları o ölçüye göre üretiriz. Ayrıntı ve numuneler tutmazsa ne yapılacağı: [`docs/mekanik-denetim.md`](../mekanik-denetim.md).

## 0 · Önce numuneleri basın (yaklaşık 45 dakika)

Tam hücreyi basmadan önce yazıcının bu hassasiyeti tutturabildiğini görün:

| Numune | Ne test eder |
|---|---|
| `coupon_frame_fit` | Gerçek bir cam lam cebe oturuyor mu, oluk açık mı, kelepçe delikleri hizalanıyor mu (bu numunenin kulaklarına somun girmez, somun `coupon_ear` ile denenir) |
| `coupon_ear` | M3 somun altıgen yuvaya giriyor mu, vida somuna dişliyor mu |
| `coupon_mesh_slot` | 0,8 mm'lik dar yarık basılabiliyor mu, ağ şeridi yarığa giriyor mu |
| `coupon_barb` | 3 mm silikon hortum dikene sıkıca geçiyor mu, delik açık mı |

Sonuçları (fotoğraf) Issue'ya yazın. Uymayan bir şey varsa bana söyleyin, ölçüyü düzeltirim.

## 1 · Baskı

| Ayar | Değer |
|---|---|
| Malzeme | Şimdilik **doğal veya düz renk PLA** (PETG yok). Parlayan, metal/karbon/ahşap katkılı, "silk" PLA değil. PLA: 210–215 °C, ilk 3 katman fan kapalı, tabla 60 °C. Hücreyi asla sıcak suyla yıkamayın (PLA ~55 °C'de yumuşar) |
| Yönlendirme | Dosyadaki gibi: düz alt yüz tablada, cep yukarı bakıyor. Kelepçe: pencere yukarı |
| Katman | 0,2 mm |
| Duvar | 4 |
| Doluluk | **%100** |
| Destek | Yok |
| Tabla | Düz ve pürüzsüz (cam veya pürüzsüz PEI): alt yüze cam yapıştırılacak |

Baskıdan sonra:
- [ ] Her iki hortum ucundaki deliğe elle 1,5 mm matkap ucu veya iğne geçirerek temizleyin.
- [ ] Alt yüzün düz olduğunu kontrol edin (düz bir yüzeye koyup sallanmamalı).
- [ ] Hücreyi fotoğraflayın.

## 2 · Alt camı yapıştırma

1. Hücreyi ve camları izopropil alkolle silin, kurumaya bırakın.
2. Hücreyi **ters çevirin** (düz alt yüz yukarı).
3. Ortadaki boşluğun çevresine, kenardan ~1 mm içeride kalacak şekilde **ince ve kesintisiz** bir silikon şeridi çekin. Boşluğun içine silikon taşırmayın; kamera onu görür.
4. Camı ortalayıp bastırın. Silikon her yerde kesintisiz bir çizgi oluşturmalı; camın altından bakarak boşluk olup olmadığını kontrol edin.
5. Üzerine hafif bir ağırlık koyup **24 saat** bekletin.

## 3 · Filtre ağını takma

1. Ağdan **2 şerit** kesin: **17,7 × 4,0 mm** (4 mm hücre için; diğer derinliklerde yükseklik = derinlik).
2. Şeritleri üstten, ince yuvalara (haznenin iki ucundaki dar yarıklar) dikkatle yerleştirin. Şerit yuvanın tabanına (alt cama) kadar inmeli.
3. Yuvanın iki ucuna kürdanla çok az silikon sürün. Ağın gözeneklerini kapatmayın.

## 4 · Üst cam: oluğa conta, kelepçeyle sıkma (v2)

Üst cam **yapıştırılmaz**, sökülebilir.

1. Üstteki cebin tabanındaki **oluğa** (haznenin çevresindeki ince kanal) akvaryum silikonunu şerit olarak doldurun, hafif taşıracak şekilde (≈0,3 mm yukarıda). Veya oluğa **0,8 mm** silikon kordon yerleştirin (1 mm kordon %50 ezilir, kullanmayın).
2. Silikon şerit **tamamen kürlenene kadar (48 saat) bekleyin, cam hiç değmesin.** Böylece cam şerite yapışmaz, sadece sıkışır ve sızdırmaz.
3. Camı cebe oturtun (cam ağ şeritlerinin üstünü de kapatır).
4. Kelepçe levhayı camın üzerine koyun, **4 adet M3 × 8 mm vidayı** köşelerdeki deliklerden geçirip alttaki somunlara sıkın (somunlar altıgen yuvaya alttan girer). Vidaları çaprazlama ve **hafifçe** sıkın: kelepçe zaten çerçevenin kenarına dayanır, camı ezemez.
5. **Silikonun sirke kokusu tamamen geçene kadar (genellikle 48 saat) hücreye canlı koymayın.** Durulayın, sonra güvenlik testine geçin.

Bakım: dört vidayı sökün, kelepçeyi ve camı kaldırın; hücreyi temizleyebilir, ağı değiştirebilir, hayvanları pipetle alabilirsiniz.

## 5 · Sızdırmazlık testi

1. Hortumları iki uca takın. Giriş: alttaki uç (−x, sol); çıkış: biraz daha yüksekteki uç (sağ).
2. Hücreyi bir kağıt havlunun üzerine koyun ve pompayla (veya şırıngayla) **yavaşça** su doldurun. Doldururken hücreyi **dik tutun, çıkış ucu yukarıda**: yalnızca eğmek yetmez, çünkü çıkış deliği camın 1,1 mm altında ve yatay hücrede tavandaki kabarcık çıkamaz.
3. 10 dakika su geçirin. Kağıt havluda ıslaklık olmamalı.
4. Hazne içinde kalan kabarcıkları not edin; varsa hücreyi hafifçe eğip çıkışa doğru yönlendirin.

Sızıntı varsa: yerini işaretleyin, kurutun, dışarıdan silikonla kapatın ve tekrar kurutun.

## 6 · Daphnia güvenlik testi (48 saat)

Basılmış plastik veya silikon suya kimyasal bırakırsa Daphnia'nın davranışı değişir; bu da sahte bir "kirlilik" sinyali verir. Gerçek ölçümlerden önce:

1. Bitmiş hücreyi kültür suyunda **48 saat** bekletin.
2. Bu suyu iki gruba ayırın: **hücre suyu** ve **kontrol** (aynı kaynaktan, hücreye değmemiş su).
3. Her gruba eşit sayıda Daphnia koyun ve 48 saat boyunca hareketsiz kalan bireyleri sayın (OECD 202 mantığıyla).
4. Sonuçları Issue'ya yazın. İki grup arasında fark olmamalı.

## Issue'ya raporlayın

- [ ] Kullanılan dilimleyici ayarları ve baskı süresi
- [ ] Bitmiş hücrenin fotoğrafı (üstten ve yandan)
- [ ] Sızdırmazlık testi sonucu
- [ ] Kabarcık durumu
- [ ] 48 saatlik güvenlik testi sonucu (hücre suyu ve kontrol)
- [ ] Hangi derinlikte hayvanlar en iyi odakta kalıyor (birden fazla sürüm basıldıysa)
