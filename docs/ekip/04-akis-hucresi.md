# 04 · Akış hücresi: baskı ve montaj

**Amaç:** Akış hücresini basmak, cam lamları ve filtre ağını yapıştırmak, sızdırmazlığını ve Daphnia için güvenli olduğunu test etmek.

**Süre:** Baskı ~1 saat + montaj 1 saat + silikonun kuruması **2–3 gün** + 48 saatlik güvenlik testi. Silikonun kuruma süresi yüzünden bu işe erken başlamak önemli.

Teknik ayrıntılar: [`hardware/flow-cell/README.md`](../../hardware/flow-cell/README.md)

![Akış hücresi kesitleri](../../hardware/flow-cell/preview_d4.png)

## Gerekenler

- [ ] Basılmış hücre: önce [`flow_cell_d4.stl`](../../hardware/flow-cell/stl/flow_cell_d4.stl), mümkünse 3,5 ve 5 mm sürümleri de
- [ ] 2 cam lam (75 × 25 mm) her hücre için
- [ ] Akvaryum silikonu (%100 silikon, **küf önleyici katkısız**)
- [ ] ~200 µm naylon veya paslanmaz çelik ağ
- [ ] 3 mm iç çaplı silikon hortum
- [ ] İzopropil alkol, kürdan, maket bıçağı, makas
- [ ] Lamların üzerine koymak için küçük bir ağırlık

## 1 · Baskı

| Ayar | Değer |
|---|---|
| Malzeme | PETG |
| Yönlendirme | Dosyadaki gibi: düz alt yüz tablada, cep yukarı bakıyor |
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

## 4 · Üst camı yapıştırma

1. Üstteki cebin tabanına, haznenin çevresine ince bir silikon şeridi çekin.
2. Camı cebe yerleştirip bastırın; cam ağ şeritlerinin üstünü de kapatır.
3. Ağırlık koyup bekletin. **Silikonun sirke kokusu tamamen geçene kadar (genellikle 48 saat) hücreye canlı koymayın.**

## 5 · Sızdırmazlık testi

1. Hortumları iki uca takın. Giriş: alttaki uç (−x, sol); çıkış: biraz daha yüksekteki uç (sağ).
2. Hücreyi bir kağıt havlunun üzerine koyun ve pompayla (veya şırıngayla) **yavaşça** su doldurun. Çıkış ucunu yukarıda tutmak hava kabarcıklarını dışarı atmaya yardım eder.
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
