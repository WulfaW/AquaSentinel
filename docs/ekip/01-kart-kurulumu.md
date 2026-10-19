# 01 · Kart kurulumu ve uzaktan erişim

**Amaç:** UNO Q'yu çalışır hale getirmek ve ABD'deki ekip üyesinin karta internet üzerinden bağlanabilmesini sağlamak. Bu sayede kod kurulumu ve hata ayıklama uzaktan yapılabilir; sizin her seferinde kartın başında olmanız gerekmez.

**Süre:** Yaklaşık 1,5–2 saat · **Gerekenler:** UNO Q, USB-C kablo, Wi-Fi erişimi olan bir bilgisayar; 5. adım için 12 V adaptör, DC jak, OTG adaptör, kamera ve multimetre

## 1 · Kartı teslim alınca

- [ ] Kutuyu ve kartı **fotoğraflayın** (dokümantasyon için).
- [ ] Kutudaki model kodunu not edin: **ABX00162** = 2 GB RAM / 16 GB, **ABX00173** = 4 GB RAM / 32 GB.

## 2 · İlk kurulum (USB ile)

1. Bilgisayara **Arduino App Lab**'ı kurun: <https://www.arduino.cc/en/software>
2. Kartı USB-C kabloyla bilgisayara bağlayın ve App Lab'ı açın. Kurulum sihirbazı başlar.
3. Sihirbazda:
   - **Kart adı:** `aquasentinel` (ağda `aquasentinel.local` olarak görünecek)
   - **Şifre:** güçlü bir şifre seçin. Şifreyi ekibe **WhatsApp/Signal üzerinden** iletin; GitHub'a veya herkese açık bir yere asla yazmayın.
   - **Wi-Fi:** kartın sürekli kalacağı yerdeki (laboratuvar) ağa bağlayın.
   - Güncelleme önerilirse kurun.
4. App Lab'daki örneklerden birini (ör. LED matris örneği) çalıştırıp kartın çalıştığını doğrulayın.

> Üniversite ağları bazen cihazların birbirini görmesini engeller. Kart Wi-Fi'ya bağlanamazsa veya sonraki adımlar çalışmazsa, telefonun mobil erişim noktasıyla deneyin ve durumu Issue'ya yazın.

## 3 · Ağ üzerinden bağlantı (aynı ağda)

Bilgisayar ve kart aynı Wi-Fi ağındayken:

1. App Lab kartı ağ üzerinden de görebilmeli. USB kablosunu çıkarıp kartın listede kalıp kalmadığını kontrol edin.
2. Bilgisayarda bir terminal açın (Windows: PowerShell) ve şunu yazın:

```bash
ssh arduino@aquasentinel.local
```

İlk bağlantıda `yes` yazın, ardından kart şifresini girin. `arduino@aquasentinel` ile başlayan bir satır görürseniz bağlantı tamam.

## 4 · Uzaktan erişim (Tailscale)

Tailscale, kartı farklı ülkelerdeki bilgisayarlarla güvenli bir özel ağa bağlar; modem veya port ayarı gerektirmez.

1. Karta SSH ile bağlıyken (3. adım):

```bash
curl -fsSL https://tailscale.com/install.sh | sh
```

```bash
sudo tailscale up
```

2. Ekranda `https://login.tailscale.com/...` ile başlayan bir bağlantı çıkar. Bu bağlantıyı **WhatsApp üzerinden Doruk'a gönderin**; Doruk kendi hesabıyla onaylar. Onaylanana kadar terminali kapatmayın.
3. Kontrol edin:

```bash
tailscale status
```

Kart listede görünüyorsa tamam. Kartın Tailscale adresini (`100.` ile başlar) Issue'ya yazın.

> Bu kurulum kartın Debian sisteminde henüz denenmedi. Bir hata çıkarsa durmayın, hata mesajının ekran görüntüsünü Issue'ya ekleyin; birlikte çözeriz.

## 5 · Güç ve kamera testi

Tasarımda kart, pompa ve vana tek bir **12 V adaptörden** beslenecek. Kart, gücü **VIN** pininden alacak; kamera da kartın tek USB-C girişine basit bir **OTG adaptörüyle** bağlanacak. Bu düzen kağıt üzerinde çalışıyor ama henüz denenmedi; bu adım onu test ediyor.

**Gerekenler:** 12 V 3 A adaptör, vidalı DC jak, USB-C OTG adaptör (USB-C erkek → USB-A dişi), kamera, multimetre, 2 jumper kablo

1. Adaptörü DC jaka takın ve prize bağlayın. **Multimetreyle ölçün:** jakın `+` vidası ile `−` vidası arasında yaklaşık **+12 V** görmelisiniz. Eksi bir değer görürseniz kutuplar terstir; devam etmeyin.
2. Adaptörü prizden çekin. Kartın USB kablosunu çıkarın.
3. Jakın **`+`** ucunu kartın **VIN** pinine, **`−`** ucunu bir **GND** pinine bağlayın. Bağlantıyı **bir kez daha** kontrol edin: ters bağlantı kartı bozabilir.
4. Adaptörü prize takın. Kart açılmalı; Linux'un tamamen açılması yaklaşık 1 dakika sürebilir.
5. Kamerayı OTG adaptöre, OTG adaptörü kartın USB-C girişine takın.
6. Bilgisayardan Wi-Fi üzerinden SSH ile bağlanın (3. bölümdeki gibi) ve kameranın görünüp görünmediğine bakın:

```bash
ls /dev/v4l/by-id/
```

Kamera adını içeren bir satır görmelisiniz. Bu çıktıyı Issue'ya yapıştırın.

**Çalışmazsa** (kart açılmıyor ya da kamera listede yok): Kartı kapatın ve durumu fotoğrafla birlikte Issue'ya yazın. Yedek plan, harici güçlü ve PD girişli bir USB-C hub ile Raspberry Pi 27 W adaptör kullanmak ([BOM](../../hardware/bom.md#fallback-only-if-vin-power--otg-camera-fails-the-board-test)).

> Geliştirme sırasında kart hem VIN'den hem de USB kablosuyla bilgisayardan beslenebilir; kart iki girişi içeride ayırıyor. Ama USB-C girişi tek olduğu için kamera takılıyken bilgisayar kablosu takılamaz. Bu sırada karta Wi-Fi üzerinden bağlanın.

## 6 · Issue'ya raporlayın

İlgili GitHub Issue'ya şunları yazın:

- [ ] Model kodu (ABX00162 / ABX00173)
- [ ] SSH bağlantısı çalıştı mı?
- [ ] Tailscale adresi (veya karşılaşılan hata)
- [ ] Kart 12 V VIN ile açıldı mı?
- [ ] `ls /dev/v4l/by-id/` çıktısı (kamera OTG adaptörle)
- [ ] Kartın ve kurulumun fotoğrafı

**Şifreyi Issue'ya yazmayın.**
