# 09 · Elektronik montaj (kalıcı kurulum)

**Amaç:** [03 · Kablolama](03-kablolama.md) rehberinde breadboard üzerinde tek tek denenen parçaları kalıcı hâle getirmek: vidalı klemensler, pertinaks (perfboard), yıldız toprak, kutuya yerleştirme. Her adımın sonunda **ölçerek** doğrulamak.

**Süre:** Yaklaşık 4 saat · **Ön koşul:** 03 tamamlandı ve test uygulaması her parçada "tamam" verdi.

**Kim için:** Daha önce lehim yapmış ama bu projeyi bilmeyen bir ekip üyesi. Her şeyin nedeni yanında yazıyor; emin olmadığınız yerde durun ve Issue [#11](https://github.com/WulfaW/AquaSentinel/issues/11)'e fotoğraf atın.

Kaynak: [`hardware/wiring/README.md`](../../hardware/wiring/README.md) bağlantı tablosu (tek doğru kaynak) ve [KiCad şeması v2](../../hardware/wiring/kicad/aquasentinel.pdf). Bu rehberle çelişirse **tablo geçerlidir**.

> **Henüz kesinleşmeyenler:** Valf modeli seçilmedi ([#50](https://github.com/WulfaW/AquaSentinel/issues/50)), kamera da seçilmedi ([#51](https://github.com/WulfaW/AquaSentinel/issues/51)). Valf yoksa 1 numaralı modülü yine takın ama **OUT+/OUT− boş kalsın**; diyot ve 100 nF takılı kalabilir. Kamera bu rehberin konusu değil (USB-C veya Wi-Fi, 12 V hattına bağlanmaz).

> **Hiçbir şey henüz fiziksel olarak doğrulanmadı.** Aşağıdaki "Geçer" değerleri hedeftir. Ölçtüğünüz gerçek değerleri sondaki forma yazın.

## Resimlerle genel bakış

![12 V güç dağıtımı ve yıldız toprak](../../hardware/wiring/images/01-guc-dagitimi.png)

**Neden böyle?** Sigorta, jaktan hemen sonra **+** hattında: aşağıda bir kısa devre olursa (ters takılmış diyot, ezilmiş kablo) önce o yanar. Kart (VIN) sigortadan sonra ama **şalterden önce** alınır, böylece ana şalter yalnızca pompa ve valfi keser; Linux aniden sönmez. Tüm GND kabloları **tek bir klemenste** buluşur (yıldız toprak), pompanın akımı kartın ince GND kablosundan geri dönmez.

![MOSFET modülü bağlantısı](../../hardware/wiring/images/02-mosfet-modulu.png)

**Neden böyle?** Pompa motoru ve valf bobini kapanırken ters gerilim darbesi üretir; diyot bunu söndürür. **Diyot ters takılırsa** modül açıldığı anda 12 V kısa devre olur ve sigorta yanar. 100 nF, motor fırçalarının gürültüsünü kaynağında keser. 10 kΩ pull-down, kart açılırken pin boşta kaldığında modülün kendiliğinden açılmasını engeller (valf kapalı, pompa durur).

![Buzzer sürücüsü](../../hardware/wiring/images/03-buzzer-transistor.png)

**Neden böyle?** Buzzer 30 mA'e kadar akım çeker; kart pini bunu doğrudan sürmemeli. Transistör 5 V hattından anahtarlar. Taban ile GND arasındaki 10 kΩ, kart açılırken buzzer'ın ötmemesi içindir.

![Yerleşim](../../hardware/wiring/images/04-yerlesim.png)

**Neden böyle?** Su sızarsa aşağı akar. Elektronik kutusu ıslak parçaların **yanında ve yüksekte** durur, asla üstünde değil. Her kablo kutuya girmeden önce aşağı sarkar (damla döngüsü), böylece kablo boyunca süzülen su yere damlar.

## Gerekenler

- [ ] 03'te kullanılan tüm parçalar (kart, 3 LR7843 modülü (klemensleri lehimlenmiş), 2× 1N4007, 2× 100 nF, 1000 µF 25 V, sigorta + tutucu, KCD4 şalter, buzzer, BC337, buton, DS18B20, dirençler)
- [ ] 4×6 cm pertinaks, erkek pin başlıkları (header), vidalı klemensler (KF2EDGV, en az 6)
- [ ] 0,5–0,75 mm² kırmızı/siyah çok telli kablo, ısıyla daralan makaron, kablo bağı
- [ ] Multimetre (DC V, süreklilik/bip, 10 A akım soketi), havya, lehim, yan keski
- [ ] Taşma tepsisi, basılmış elektronik kutusu (`hardware/enclosure`)

## Önce okuyun: güvenlik

1. **Kablo takıp çıkarırken adaptör prizden çekili.** Her seferinde.
2. **Güç vermeden önce ölçün** (Adım 4). İlk enerji her zaman ana şalter **kapalıyken** verilir.
3. **Kartı kapatmadan önce** Linux'u kapatın (`sudo poweroff`, Doruk uzaktan yapabilir), sonra adaptörü çekin.
4. **Su yokken** test edin. Pompa birkaç dakika kuru dönebilir, valf susuz açılıp kapanabilir.
5. 12 V kabloları breadboard'a ve pertinaksın ince yollarına **girmez**; yalnızca klemenslerden geçer.

## Adım 0 · Adaptörü ölçün (E1)

1. Adaptörü prize takın, hiçbir şeye bağlamayın.
2. Multimetre DC V: kırmızı prob jakın **içine** (merkez), siyah prob **dışına**.
3. **Geçer:** +11,5 ile +12,8 V arası, **artı işaretli**. Eksi okursanız adaptör ters kutuplu: kullanmayın.

**Neden?** Kartın girişi ters gerilimle denenmiş ama üretici "yalnızca doğru kutupla çalışır" diyor; modüllerde, kondansatörde ve buzzer'da hiçbir koruma yok.

## Adım 1 · Güç dağıtımı ve yıldız toprak

1. Bir klemensi **yıldız GND** olarak ayırın (iki yuvalıysa iki klemensi kısa bir kablo ile birleştirin).
2. Jak **−** → yıldız GND (kalın siyah).
3. Jak **+** → sigorta tutucusu → çıkışı bir klemense (**+12V**).
4. +12V klemensinden iki kablo: biri karta **VIN** (ince olabilir), biri **ana şaltere** (kalın).
5. Şalterin çıkışından (**+12V_SW**) iki kalın kablo: 1 ve 2 numaralı modüllerin **DC+** girişine.
6. Her modülün **DC−** girişinden yıldız GND'ye ayrı bir kalın siyah kablo. Kartın **GND** pininden de yıldız GND'ye ayrı bir kablo.
7. **1000 µF** kondansatör: modüllere en yakın yerde, **uzun bacak (+) → +12V_SW**, **çizgili taraf (−) → yıldız GND**.

> **Ana şalterin ışığı:** KCD4 ışıklı bir anahtardır; ürün sayfası lambanın gerilimini ve bacaklarını yazmıyor. Önce yalnızca **iki anahtar bacağını** bağlayın: süreklilik modunda hangi iki bacak AÇIK konumda bip veriyorsa onlar. Varsa üçüncü bacak lambanın dönüşüdür; yalnızca lambanın 12 V olduğu doğrulanırsa GND'ye bağlanır. Lamba yanmazsa sorun değil.

**Fotoğraf:** Klemenslerin üstten net bir fotoğrafı.

> **LR7843 kartında:** `DC+` ve `OUT+` tek bir `+` ucudur, `OUT−` = `LOAD`, `DC−` = `−`, sinyal = `IN` (ya da `PWM`) / `GND`. Aşağıda bu adlarla okuyun; ayrıntı [03'te](03-kablolama.md).

## Adım 2 · Modüllerin yük tarafı

1. **Pompa:** kırmızı (+) → modül #2 **OUT+**, siyah (−) → **OUT−**. Pompa ters yöne dönerse bu ikisini yer değiştirin.
2. **Valf** (varsa): iki kablo modül #1 **OUT+/OUT−** (valfin yönü yoktur).
3. Her modülde aynı iki vidaya: **1N4007** (**gri çizgi OUT+ tarafında**) ve **100 nF** (yönü yok). Bacakları kısaltın, makaronla yalıtın, birbirine değmesin.
4. Pompa ve valf kablolarını kendi içinde hafifçe **bükün** (bükümlü çift): gürültü daha az yayılır.

## Adım 3 · Pertinaks (sinyal kartı)

Breadboard'daki küçük parçalar 4×6 cm pertinaksa lehimlenir. Üç uzun lehim hattı açın: **GND**, **3.3V**, **5V**. Karta erkek pin başlıklarıyla, jumper kablolarla bağlanır.

| Pertinaksta | Bağlantı | Not |
|---|---|---|
| R1 10 kΩ | D5 hattı ↔ GND hattı | valf pull-down |
| R2 10 kΩ | D6 hattı ↔ GND hattı | pompa pull-down |
| R3 1 kΩ | D7 hattı ↔ BC337 **B** | |
| R5 10 kΩ | BC337 **B** ↔ GND hattı | buzzer açılışta susar |
| BC337 | **C** ↔ buzzer −, **E** ↔ GND hattı | bacak sırası resim 3'te (düz yüz size bakarken C·B·E) |
| Buzzer | + ↔ 5V hattı | |
| R4 4,7 kΩ | D2 hattı ↔ 3.3V hattı | DS18B20 pull-up |
| DS18B20 | kırmızı → 3.3V, siyah → GND, sarı → D2 | |
| Buton | bir bacak D4, diğeri GND | direnç gerekmez |
| Modül sinyalleri | D5 → modül #1 SIG, D6 → modül #2 SIG, GND hattı → iki modülün sinyal GND'si | |

Kartla pertinaks arasında **D2, D4, D5, D6, D7, 3.3V, 5V, GND** kabloları gider. **D0, D1 ve D3'ü kullanmayın** (D0/D1 seri port; D3 5 V'a dayanıklı değil).

**Fotoğraf:** Pertinaksın iki yüzü (lehim tarafı dahil).

## Adım 4 · Güç vermeden önce ölçün (E2)

Adaptör prizde **değil**, multimetre süreklilik (bip) modunda:

| Ölçülen iki nokta | Doğru sonuç | Bip öterse |
|---|---|---|
| Jak + ↔ yıldız GND | bip yok (1000 µF varken bir an bip olabilir, sonra susmalı) | kısa devre var: hiçbir yere güç vermeyin |
| +12V_SW ↔ yıldız GND (şalter AÇIK) | aynı | diyot veya kondansatör ters olabilir |
| Modül OUT+ ↔ OUT− | bip yok (diyot yönünde küçük bir değer okunabilir) | yük veya diyot kısa |
| Kartın 5V ↔ GND, 3.3V ↔ GND | bip yok | pertinaksta lehim köprüsü |
| Yıldız GND ↔ kart GND ↔ her modülün DC− ↔ sinyal GND | **bip var** | toprak kablosu kopuk |
| Sigorta tutucusu, jak + tarafında mı? | evet (gözle) | sigortayı + hattına taşıyın |

## Adım 5 · İlk enerji (E3, E4)

1. **Ana şalter KAPALI.** Adaptörü takın.
2. Kart açılmalı (20–30 sn Linux açılışı). Modüllerin DC+ girişinde **0 V** ölçün (**E3**).
3. Şalteri **AÇIN.** Modüllerin DC+ girişinde ≈ 12 V. Pompa **dönmemeli**, valf **tık etmemeli** (**E4**).
4. Ana uygulama yüklüyse: LED matriste **FAIL** ve aralıklı buzzer sesi **normaldir** (cihaz FAILSAFE durumunda açılır; çıkmak için Linux'un çalışıyor olması ve cihazdaki düğmeye basılması gerekir). Test uygulaması yüklüyse her şey sessiz kalır.
5. Şalteri kapatın: kart açık kalmalı. Kart da sönüyorsa VIN kablosu şalterden sonra alınmış (Adım 1.4'e dönün).

## Adım 6 · Yük altında ölçümler (E5–E9)

Test uygulamasını çalıştırın ([03, Adım 0](03-kablolama.md#adım-0--test-uygulamasını-karta-yükleyin)). Pompanın 5 saniyelik adımında ölçün; daha uzun ölçüm için Doruk pompayı elle açık tutabilir.

| # | Ölçüm | Nasıl | Geçer | Neden |
|---|---|---|---|---|
| E5 | Pompa dönerken modül #2 **OUT+ ↔ OUT−** gerilimi | DC V | ≥ 11 V | MOSFET'in 3,3 V ile tam açıldığı veri sayfasında garanti değil |
| E6 | Pompa akımı: sabit ve kalkışta | Multimetre **10 A soketinde**, pompa kablosuna seri | değerleri yazın | 0,42 A satıcının bilgisi, ölçülmedi |
| E7 | 30 dk pompa açıkken modül sıcaklığı | Elle / IR termometre | elle tutulabilir (< 50 °C) | E5 ile aynı |
| E8 | Pompa kalkarken +12V_SW gerilimi | DC V (varsa MIN/MAX modu) | 10 V'un üstünde, kart yeniden başlamıyor | besleme çökmesi |
| E9 | Pompa birkaç saniyede bir açılıp kapanırken sıcaklık okuması | test uygulaması çıktısı | −126 veya NaN yok | motor gürültüsü |

> **E5 düşük çıkarsa (11 V'tan az) veya modül ısınırsa:** pompayı hemen kapatın, Issue'ya ölçümü yazın. Çözüm yazılımda değil, donanımda (mantık seviyeli modül veya küçük bir transistörlü seviye çevirici). Ne alınacağına ekip birlikte karar verir.

## Adım 7 · Kutuya yerleştirme

1. Kart, modüller ve pertinaks kutuya. Elektronik kutusu taşma tepsisinin **yanında**, ıslak parçalardan **yüksekte** (resim 4).
2. Dışarı çıkan her kablo (pompa, valf, sıcaklık probu, 12 V) kutuya girmeden önce **aşağı sarksın** (damla döngüsü), kablo bağıyla sabitleyin.
3. Mevcut kutu modelinde sigorta tutucusu, ana şalter ve 3. modül için yer/delik yok; kutu revizyonu [#58](https://github.com/WulfaW/AquaSentinel/issues/58)'de. O gelene kadar şalter ve sigorta kutunun dışında, kuru bir yere çift taraflı bantla sabitlenebilir.
4. Son bir kez Adım 5'i tekrarlayın.

## Rapor formu (Issue #11'e kopyalayın)

```text
Tarih / yapan:
E1 adaptör:            ____ V, kutup + ✓/✗
E2 kısa devre testi:   ✓/✗   (bip veren nokta: ____)
E3 şalter kapalı:      modül DC+ ____ V, kart açık ✓/✗
E4 açılış:             pompa/valf kapalı ✓/✗, FAIL + bip ✓/✗
E5 OUT+↔OUT− (pompa):  ____ V
E6 pompa akımı:        sabit ____ A, kalkış ____ A (ölçülebildiyse)
E7 modül sıcaklığı:    30 dk sonra ____ (elle/°C)
E8 kalkışta 12V_SW:    en düşük ____ V, kart reset ✓/✗
E9 sıcaklık okuması:   pompa açılıp kapanırken hata ✓/✗
Valf modeli (varsa):   ____ , akımı ____ A
Fotoğraflar: klemensler, pertinaks (2 yüz), kutu içi, damla döngüleri
```

## Sorun giderme

| Belirti | Kontrol |
|---|---|
| Adaptörü takınca sigorta yandı | Diyotlardan biri ters (gri çizgi OUT− tarafında) veya 1000 µF ters. Adım 4'ü tekrarlayın |
| Kart pompa kalkarken yeniden başlıyor | E8 değerini yazın; VIN kablosu sigortadan ayrı mı geliyor? 1000 µF modüllerin yanında mı? |
| Sıcaklık yalnızca pompa çalışırken bozuluyor | Prob kablosunu pompa kablolarından uzaklaştırın, 100 nF pompa vidalarında mı? |
| Modül ısınıyor | E5'e bakın; diyot yönünü kontrol edin |
| Diğer belirtiler | [03 · Sorun giderme](03-kablolama.md#sorun-giderme) |
