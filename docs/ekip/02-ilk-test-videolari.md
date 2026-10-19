# 02 · İlk test videoları

**Amaç:** Kart gelmeden görüntü işleme yazılımını geliştirebilmek için Daphnia'ların kısa videolarını çekmek. Bu videolar yazılım tarafının en önemli girdisi; ne kadar erken gelirse o kadar iyi.

**Süre:** Yaklaşık 2 saat · **Kart gerekmez**

## Gerekenler

- [ ] *Daphnia magna* kültürü
- [ ] Sığ, şeffaf bir kap: petri kabı ya da iki lam arasında ince bir hazne (**su derinliği 3–5 mm**)
- [ ] Alttan beyaz ışık: LED panel, ışık masası ya da tam parlaklıkta beyaz ekranlı bir tablet
- [ ] Kamera: USB kamera, laptop kamerası ya da tripoddaki bir telefon
- [ ] Ölçek: kabın altına milimetrik kağıt ya da yanına cetvel (piksel → mm dönüşümü için şart)
- [ ] Termometre

## Hazırlık

1. **Hayvanlar:** Aynı kültürden, mümkünse benzer büyüklükte bireyler seçin. Ayrıca bir grup yavru (<24 saatlik) ayırın.
2. **Su:** Kültürün kendi ortamını kullanın. Sıcaklık **20 ± 2 °C** olsun ve kaydedin.
3. **Alışma:** Hayvanları kaba aktardıktan sonra kayda başlamadan **en az 15 dakika** bekleyin.
4. **Işık:** Işık alttan gelsin; hayvanlar beyaz zeminde koyu siluet olarak görünmeli. Mümkünse oda ışığını kapatın ya da kayıt boyunca hiç değiştirmeyin.

## Kamera ayarları

- Kamera **sabit** dursun (tripod ya da tutucu), kaba **dik** baksın.
- Netlik hayvanların yüzdüğü düzlemde olsun.
- **Otomatik odak, otomatik pozlama ve otomatik beyaz dengesi kapalı olmalı.** Telefonda ekrana uzun basarak AE/AF kilidi açılabilir. Bu önemli: parlaklık kendiliğinden değişirse yazılım bunu hareket sanar.
- En az **1280×720**, **30 FPS**.
- Ölçek her karede görünsün.

## Çekilecek videolar

Her biri **2–3 dakika** (boş kap 30 saniye yeterli):

| # | Dosya adı örneği | İçerik |
|---|---|---|
| 1 | `2026-10-24_bos_kap_01.mp4` | Hayvansız kap (arka plan referansı) |
| 2 | `2026-10-24_normal_az_01.mp4` | ~5 yetişkin birey |
| 3 | `2026-10-24_normal_cok_01.mp4` | ~15–20 birey (üst üste binme testi) |
| 4 | `2026-10-24_yavru_01.mp4` | ~10 yavru (<24 saat) |
| 5 | `2026-10-24_zor_durum_01.mp4` | Kabarcık, kenarda duran hayvanlar, 10 saniyeliğine ışığı kısıp açma |
| 6 | `2026-10-24_stres_01.mp4` | *İsteğe bağlı, yalnızca laboratuvar sorumlusunun onayıyla:* düşük tehlikeli bir referans madde (ör. NaCl) eklendikten önce ve sonra |

**Dosya adı kuralı:** `tarih_tur_sira.mp4` · küçük harf · Türkçe karakter yok · boşluk yerine alt çizgi.

## Her video için not

Ortak klasördeki `notlar.csv` dosyasına her video için bir satır ekleyin:

```text
dosya, tarih_saat, sicaklik_c, birey_sayisi, yas (yetiskin/yavru), ortam, kamera, cozunurluk, fps, isik, gozlem
```

## Yükleme

Videolar **GitHub'a değil**, ekibin ortak Drive klasörüne yüklenir (link: *eklenecek*). Yükledikten sonra GitHub'daki ilgili Issue'ya kısa bir yorum yazın.

## Kontrol listesi

- [ ] Hayvanlar keskin ve zeminden net ayrılıyor
- [ ] Ölçek her karede görünüyor
- [ ] Kayıt boyunca parlaklık değişmiyor (5 numaralı video hariç)
- [ ] Kamera hiç oynamıyor
- [ ] Her video için `notlar.csv` satırı var
