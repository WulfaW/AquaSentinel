# 01 · Kart kurulumu ve uzaktan erişim

**Amaç:** UNO Q'yu çalışır hale getirmek ve ABD'deki ekip üyesinin karta internet üzerinden bağlanabilmesini sağlamak. Bu sayede kod kurulumu ve hata ayıklama uzaktan yapılabilir; sizin her seferinde kartın başında olmanız gerekmez.

**Süre:** Yaklaşık 1,5–2 saat · **Gerekenler:** UNO Q, USB-C kablo, Wi-Fi erişimi olan bir bilgisayar; 5. adım için 12 V adaptör, DC jak, ESP32-CAM ve multimetre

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

> UNO Q'da ana uygulama çalışıyor. Kurulum sırasında hata çıkarsa ekran görüntüsünü Issue'ya ekleyin.

## 5 · Güç ve kamera testi

Tasarımda kart ve pompa tek bir **12 V adaptörden** beslenecek. Kart gücü **VIN** pininden alacak. ESP32-CAM kendi 5 V adaptöründen besleniyor ve Wi-Fi üzerinden yayın yapıyor ([08](08-esp32-cam.md)). 12 V adaptör eksik.

**Gerekenler:** 12 V ≥ 2 A adaptör (5,5×2,1 mm, ortası +), vidalı DC jak, multimetre, 2 jumper kablo

1. Adaptörü DC jaka takın ve prize bağlayın. **Multimetreyle ölçün:** jakın `+` vidası ile `−` vidası arasında yaklaşık **+12 V** görmelisiniz. Eksi bir değer görürseniz kutuplar terstir; devam etmeyin.
2. Adaptörü prizden çekin. Kartın USB kablosunu çıkarın.
3. Jakın **`+`** ucunu kartın **VIN** pinine, **`−`** ucunu bir **GND** pinine bağlayın. Bağlantıyı **bir kez daha** kontrol edin: ters bağlantı kartı bozabilir.
4. Adaptörü prize takın. Kart açılmalı; Linux'un tamamen açılması yaklaşık 1 dakika sürebilir.
5. [Kamera rehberi](08-esp32-cam.md) ile UNO Q'da Wi-Fi yayınını kontrol edin. Sorun çıkarsa kartı kapatın ve durumu fotoğrafla birlikte Issue'ya yazın.

## 6 · Issue'ya raporlayın

İlgili GitHub Issue'ya şunları yazın:

- [ ] Model kodu (ABX00162 / ABX00173)
- [ ] SSH bağlantısı çalıştı mı?
- [ ] Tailscale adresi (veya karşılaşılan hata)
- [ ] Kart 12 V VIN ile açıldı mı?
- [ ] ESP32-CAM yayını karttan okunuyor mu?
- [ ] Kartın ve kurulumun fotoğrafı

**Şifreyi Issue'ya yazmayın.**
