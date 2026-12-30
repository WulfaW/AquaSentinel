# 03 · Kablolama ve bileşen testi

**Amaç:** Pompa, buzzer ve butonu karta bağlamak ve her birini ayrı ayrı test etmek.

> Şema ve test uygulaması tüm seçenekleri gösterir. Bu kurulumda tek LR7843 pompa için (D6). D5 vana çıkışı ayrıldı, D2 boş. D7 buzzer FAILSAFE'te ötüyor. D4 bağlı, tam sistem testi bekliyor. 12 V adaptör eksik ve pompa bağlı değil.

**Süre:** Yaklaşık 3 saat · **Ön koşul:** [01 · Kart kurulumu](01-kart-kurulumu.md) tamamlandı (özellikle 5. bölümdeki 12 V VIN testi)

Teknik ayrıntılar ve şema: [`hardware/wiring/README.md`](../../hardware/wiring/README.md)

![Bağlantı şeması](../../hardware/wiring/kicad/aquasentinel.png)

> Şema v2 (1 Aralık) sigortayı, ana şalteri, 1000 µF ve 100 nF kondansatörleri, 1N4007 diyotları ve buzzer transistörünün taban pull-down direncini gösterir. Çelişki görürseniz **[`hardware/wiring/README.md`](../../hardware/wiring/README.md) tablosu geçerlidir**.
>
> Bu rehber breadboard üzerinde **parça testi** içindir. Testler geçince kalıcı montaj, ölçümler ve resimli anlatım: **[09 · Elektronik montaj](09-elektronik-montaj.md)**.

Yazdırmak için: [PDF](../../hardware/wiring/kicad/aquasentinel.pdf)

## Gerekenler

- [ ] UNO Q, 12 V ≥ 2 A adaptör (5,5×2,1 mm, ortası +), vidalı DC jak
- [ ] 1× LR7843 MOSFET modülü, 1N4007 diyot
- [ ] 3 A cam sigorta (5×20) ve sigorta tutucu, ana şalter (KCD4)
- [ ] Peristaltik pompa
- [ ] Aktif buzzer, BC337 transistör, 1 kΩ direnç
- [ ] 16 mm buton (D4, bağlı)
- [ ] 2× 10 kΩ direnç (D6 ve buzzer transistörü tabanı için pull-down)
- [ ] 1000 µF 25 V kondansatör, 1× 100 nF kondansatör
- [ ] Vidalı klemensler, breadboard, jumper kablolar (M-F ve M-M), 12 V hatları için kalın kablo (≥ 0,5 mm²), ısıyla daralan makaron
- [ ] Multimetre, havya ve lehim teli, küçük tornavida

## Önce okuyun: güvenlik

1. **Kablo takıp çıkarırken 12 V adaptör prizden çekili olsun.** Her seferinde.
2. **Her adımdan sonra bağlantıyı şemayla karşılaştırın, sonra güç verin.**
3. **İlk testler susuz yapılır.** Pompadan su geçirmeden test edin; kısa süreli kuru çalışma zarar vermez.
4. **12 V kabloları breadboard'a girmez.** 12 V yalnızca vidalı klemensler ve kalın kablo üzerinden gider. Breadboard yalnızca 3,3 V ve 5 V sinyaller içindir.
5. **Diyot yönü önemli:** diyotun **çizgili ucu** her zaman **+12 V** tarafına gelir. Ters takılırsa MOSFET açıldığında kısa devre olur.
6. **Ana şalter yalnızca pompa hattını keser.** Kartın gücü (VIN) şalterden önce, sigortadan sonra ayrılır; böylece şalteri kapatmak Linux'u aniden söndürmez. Kartı kapatmadan önce Doruk'a söyleyin (`sudo poweroff`), sonra adaptörü çekin.
7. **Her adımı fotoğraflayın.**

## Pin haritası

| Kart pini | Nereye | Ne yapar |
|---|---|---|
| **VIN** | DC jak + (12 V) | Kartın gücü |
| **GND** | DC jak −, tüm GND'ler | Ortak toprak |
| **5V** | Buzzer + | |
| **D2** | Boş | DS18B20 yok |
| **D4** | Buton (diğer bacağı GND) | Alarm sıfırlama |
| **D5** | Boş | Vana çıkışı ayrıldı |
| **D6** | 2 numaralı MOSFET modülünün sinyal girişi | Pompa |
| **D7** | 1 kΩ → transistör | Buzzer |

**D0, D1 ve D3'ü kullanmayın** (D0/D1 seri port, D3 5 V'a dayanıklı değil).

> **Modül: LR7843.** Bu rehberde `DC+ DC− OUT+ OUT−` diye geçen uçlar bu kartta şöyledir:
>
> | Rehberde | LR7843 kartında |
> |---|---|
> | `DC+` ve `OUT+` | tek uç: `+` (ya da `V+`). Şalterden gelen kablo, yükün +'sı, diyotun çizgili ucu ve kondansatör hep burada birleşir |
> | `OUT−` | `LOAD` |
> | `DC−` | güç tarafındaki `−` (ya da `GND`) |
> | sinyal girişi / sinyal GND | sinyal tarafındaki `IN` (bazı kartlarda `PWM`) / `GND` |
>
> Vidalı klemensler ve pinler poşette ayrı gelir, **önce lehimleyin**. `+` ucunda dörde kadar kablo buluşur: hepsini klemenste ya da pertinaksta birleştirip vidaya tek kablo sokun. Sinyal GND kablosu bu kartta **şart**. Bağlamadan önce kartın üzerindeki yazıyı okuyun; emin olamazsanız fotoğrafını Issue'ya ekleyin.

## Adım 0 · Test uygulamasını karta yükleyin

Test uygulaması her parçayı ayrı ayrı çalıştırır ve sonucu yazar. Her kablolama adımından sonra yeniden çalıştırabilirsiniz; henüz bağlanmamış parçalar için "bulunamadı/basılmadı" yazması normaldir.

**Kolay yol:** Doruk, Tailscale üzerinden uygulamayı uzaktan karta kurar ve çalıştırır. Siz yalnızca izler, sesleri dinlersiniz.

**Kendiniz yapmak isterseniz** (repo bilgisayarınızda indirilmiş olmalı), repo klasöründe:

```bash
scp -r hardware/wiring/test-app arduino@aquasentinel.local:~/ArduinoApps/aquasentinel-hw-test
```

Sonra App Lab'da **AquaSentinel hardware test** uygulamasını açıp **Run**'a basın. Çıktılar App Lab'ın konsolunda görünür.

> Ana uygulamada FAILSAFE buzzer'ı kartta denendi. Parça testlerinin sonuçlarını ayrı yazın.

## Adım 1 · 12 V güç dağıtımı

![12 V güç dağıtımı](../../hardware/wiring/images/01-guc-dagitimi.png)

1. DC jakın **+** vidasından çıkan kabloyu **3 A sigortadan** geçirin. Sigortanın çıkışından iki kablo ayrılır: biri kartın **VIN** pinine (hep açık), diğeri **ana şalterin** girişine.
2. Şalterin çıkışını pompa modülünün **güç +** girişine bağlayın.
3. DC jakın **−** vidasından kartın **GND** pinine ve modülün **güç −** girişine ayrı kablo çekin.
4. **1000 µF kondansatörü** modülün güç girişlerine yakın bağlayın: **uzun bacak (+) şalter çıkışına, çizgili taraf (−) GND'ye**. Pompa başlarken oluşan gerilim düşmesini yumuşatır.
5. Bir vida klemensine birden fazla kablo giriyorsa uçları birlikte büküp sıkıca vidalayın; kablo çekince çıkmamalı. Açıkta kalan lehim ve uçları makaronla yalıtın.

**Kontrol:** Adaptörü takın, **şalter açık** iken kart açılmalı. Multimetreyle modülün güç girişlerinde de ≈ +12 V ölçün. Şalteri kapatınca modülde 0 V, kartta güç **kalmalı**. Sonra adaptörü çekin.

## Adım 2 · D5 (ayrıldı)

Bu adımı atlayın. Vana alınmadı. Test uygulamasındaki D5 komutu boş çıkışa gider.

## Adım 3 · Pompa (D6)

1. Pompanın **+** kablosunu (genelde kırmızı) modülün **OUT+**'ına, **−** kablosunu **OUT−**'ına bağlayın. Pompa ters yönde dönerse bu iki kabloyu yer değiştirin.
2. 1N4007 diyotu: **çizgili uç OUT+**, diğer uç **OUT−**; yanına **100 nF kondansatör** (OUT+ ile OUT− arası).
3. **D6** → modülün sinyal girişi, **GND** → sinyal GND.
4. **D6** ile **GND** arasına **10 kΩ**.

**Test:** 5. adımda pompa 5 saniye dönmeli. Su testinde pompa durduktan sonra akışı ayrıca kaydedin.

## Adım 4 · Buzzer (D7)

Transistörün düz yüzü size bakarken bacaklar soldan sağa: **BC337 → C, B, E** · **2N2222 (TO-92) → E, B, C**. Emin değilseniz paketin datasheet'ine bakın.

1. Buzzer'ın **+** bacağını (uzun bacak veya + işareti) kartın **5V** pinine bağlayın.
2. Buzzer'ın **−** bacağını transistörün **C** (collector) bacağına bağlayın.
3. Transistörün **E** (emitter) bacağını **GND**'ye bağlayın.
4. Kartın **D7** pinini **1 kΩ** direnç üzerinden transistörün **B** (base) bacağına bağlayın.
5. Transistörün **B** bacağı ile **GND** arasına **10 kΩ** direnç takın (kart açılırken buzzer ötmesin).

**Test:** 3. adımda buzzer 1 saniye ötmeli.

## Adım 5 · Buton (D4)

Butonun bir bacağını **D4**'e, diğer bacağını **GND**'ye bağlayın. Direnç gerekmez; kart kendi iç direncini kullanır.

**Test:** 2. adımda butona basınca "BASILDI ✓" yazmalı.

## Adım 6 · Sıcaklık sensörü (D2)

DS18B20 ve 4,7 kΩ direnç alınmadı. Bu adımı atlayın.

## Sorun giderme

| Belirti | Kontrol |
|---|---|
| Kart açılmıyor | DC jak kutupları; VIN ve GND doğru pinlerde mi? |
| Pompa hiç çalışmıyor | Modülün güç girişinde 12 V var mı? Sinyal kablosu doğru pinde mi? Sinyal GND bağlı mı? |
| Pompa sürekli çalışıyor | 10 kΩ pull-down takılı mı? Modülün OUT− ve OUT+ yerleri karışmış olabilir |
| MOSFET modülü çok ısınıyor | Diyot ters olabilir; hemen gücü kesin |
| Şalteri kapatınca kart da sönüyor | Kartın VIN kablosu şalterden **sonra** bağlanmış; sigortanın çıkışına, şalterden önce alın |
| Buzzer ötmüyor | Transistör bacak sırası; buzzer'ın + bacağı 5V'ta mı? |

## Issue'ya raporlayın

- [ ] Test uygulamasının çıktısı (konsoldaki metni kopyalayın)
- [ ] Her parçanın sonucu: buton · buzzer · pompa
- [ ] Bitmiş kablolamanın üstten çekilmiş net bir fotoğrafı
- [ ] MOSFET modülünüzün yakından fotoğrafı (üzerindeki yazılar okunacak şekilde)
